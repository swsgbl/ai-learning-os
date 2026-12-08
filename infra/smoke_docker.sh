#!/usr/bin/env bash
# M8-00/M9-01 Docker 生产本地版冒烟（假定 compose 栈已 up）
# 用法：bash infra/smoke_docker.sh
set -euo pipefail
cd "$(dirname "$0")/.."

COMPOSE="docker compose -f infra/docker-compose.yml --profile local"
API=http://127.0.0.1:8000
WEB="http://127.0.0.1:${AIOS_WEB_PORT:-3000}"

say() { printf '[smoke] %s\n' "$*"; }
fail() { printf '[smoke] FAIL: %s\n' "$*" >&2; exit 1; }

wait_healthy() {
  local svc="$1" tries="${2:-60}" cid
  cid=$($COMPOSE ps -q "$svc")
  [ -n "$cid" ] || fail "$svc 容器不存在（栈未启动？）"
  for _ in $(seq 1 "$tries"); do
    if [ "$(docker inspect -f '{{.State.Health.Status}}' "$cid" 2>/dev/null)" = "healthy" ]; then
      say "$svc healthy"
      return 0
    fi
    sleep 2
  done
  fail "$svc 在 $((tries * 2))s 内未达 healthy"
}

http_code() { curl -s -o /dev/null -w '%{http_code}' -m 15 "$1"; }

# --- 1. 全服务 healthy ---
for svc in postgres redis minio api web livekit; do
  wait_healthy "$svc"
done

# --- 2. 豁免端点 + Web ---
say "auth probe"
status=$(curl -s -m 15 "$API/api/v1/auth/status")
enabled=$(printf '%s' "$status" | python3 -c 'import json,sys; print(json.load(sys.stdin)["auth_enabled"])')
say "auth_enabled = $enabled"

for path in /health /api/v1/version /api/v1/auth/status; do
  code=$(http_code "$API$path")
  [ "$code" = "200" ] || fail "API $path -> $code"
  say "GET $path -> 200"
done

expected_version=$(tr -d '[:space:]' < VERSION)
got_version=$(curl -s -m 15 "$API/api/v1/version" | python3 -c 'import json,sys; print(json.load(sys.stdin)["version"])')
[ "$got_version" = "$expected_version" ] || fail "/api/v1/version 返回 $got_version，期望 $expected_version"
say "version = $got_version"

code=$(http_code "$WEB/")
[ "$code" = "200" ] || fail "Web 首页 -> $code"
say "GET Web / -> 200"

code=$(http_code "$WEB/login")
[ "$code" = "200" ] || fail "Web /login -> $code"
say "GET Web /login -> 200"

# --- CORS preflight 与 Web 端口一致性（M9-04/M9-08）---
# 公开模式 CORS 不含 localhost —— 目标 origin 从 AIOS_CORS_ORIGINS 第一项取
origin="${AIOS_CORS_ORIGINS:-}"
origin="${origin%%,*}"
origin="${origin:-http://localhost:${AIOS_WEB_PORT:-3000}}"
aco=$(curl -s -m 15 -X OPTIONS -o /dev/null -D - \
  -H "Origin: $origin" -H "Access-Control-Request-Method: GET" \
  "$API/api/v1/papers" | tr -d '\015' | grep -i '^access-control-allow-origin:' | cut -d' ' -f2)
[ "$aco" = "$origin" ] || fail "CORS preflight allow-origin=$aco 期望 $origin（AIOS_WEB_PORT 自定义时 CORS 必须一致）"
say "CORS preflight $origin -> $aco"

# --- 宿主端口绑定（M9-07/M9-08 两态）：数据面（postgres/redis/minio）永远 loopback；
# 边缘服务（api/web/livekit）默认 loopback，公开模式（AIOS_BIND_IP=0.0.0.0）可公开 ---
DATA_SVCS="postgres redis minio"
EDGE_SVCS="api web livekit"
PUBLIC_MODE=false
case "${AIOS_BIND_IP:-127.0.0.1}" in
  0.0.0.0|::|*) if [ "${AIOS_BIND_IP:-127.0.0.1}" != "127.0.0.1" ] && [ "${AIOS_BIND_IP:-127.0.0.1}" != "::1" ]; then PUBLIC_MODE=true; fi ;;
esac
for svc in $DATA_SVCS; do
  cid=$($COMPOSE ps -q "$svc")
  bad=$(docker port "$cid" | grep -v '127.0.0.1' | grep -vE '^$' | head -1 || true)
  [ -z "$bad" ] || fail "$svc（数据面）存在非 loopback 绑定: $bad —— 数据面永不公开"
done
if [ "$PUBLIC_MODE" = "true" ]; then
  say "public mode: data services loopback-only verified; edge services may be public"
else
  for svc in $EDGE_SVCS; do
    cid=$($COMPOSE ps -q "$svc")
    bad=$(docker port "$cid" | grep -v '127.0.0.1' | grep -vE '^$' | head -1 || true)
    [ -z "$bad" ] || fail "$svc 存在非 loopback 绑定: $bad（默认模式必须全 loopback）"
  done
  say "all host ports bound to 127.0.0.1 (default mode)"
fi

# --- 3. /papers 认证两态断言 ---
case "$enabled" in
  True)
    code=$(http_code "$API/api/v1/papers")
    [ "$code" = "401" ] || fail "认证开启时无 token /papers 应 401，实得 $code"
    say "GET /papers without token -> 401 (gate enforced)"
    AUTH=""  # 真实 token 在 register/login 后补上（见第 5 节）
    ;;
  False)
    code=$(http_code "$API/api/v1/papers")
    [ "$code" = "200" ] || fail "认证关闭时 /papers 应直通 200，实得 $code"
    say "GET /papers without token -> 200 (auth disabled, honest status)"
    AUTH=""
    ;;
  *)
    fail "auth/status 响应异常: $status"
    ;;
esac

# --- 4. 认证开启时 register/login/me 闭环 ---
if [ "$enabled" = "True" ]; then
  smoke_user="smoke_$$_$RANDOM"
  auth_body="{\"username\":\"$smoke_user\",\"password\":\"smoke-password-123\"}"
  rcode=$(curl -s -o /dev/null -w '%{http_code}' -m 15 -X POST -H 'Content-Type: application/json' -d "$auth_body" "$API/api/v1/auth/register")
  [ "$rcode" = "201" ] || fail "register -> $rcode"
  token=$(curl -s -m 15 -X POST -H 'Content-Type: application/json' -d "$auth_body" "$API/api/v1/auth/login" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
  [ -n "$token" ] || fail "login 未返回 token"
  mcode=$(curl -s -o /dev/null -w '%{http_code}' -m 15 -H "Authorization: Bearer $token" "$API/api/v1/auth/me")
  [ "$mcode" = "200" ] || fail "me with token -> $mcode"
  say "register/login/me -> 201/200/200"
fi

# --- 5. 上传 -> 重启 -> 读回（开启时带 token）---
payload=$(mktemp /tmp/smoke-payload-XXXXXX.json)
trap 'rm -f "$payload"' EXIT
if command -v cygpath >/dev/null 2>&1; then
  payload_curl=$(cygpath -m "$payload")
else
  payload_curl="$payload"
fi
printf '{"question":"does the object survive an api restart?"}' > "$payload"

if [ "$enabled" = "True" ]; then
  # 换上真实 token
  AUTH="Authorization: Bearer $token"
fi

resp=$(curl -s -m 30 -H "$AUTH" -F "file=@$payload_curl;type=application/json" "$API/api/v1/resources/upload")
rid=$(printf '%s' "$resp" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("id",""))')
[ -n "$rid" ] || fail "上传失败: $resp"
say "uploaded resource_id=$rid"

say "restarting api ..."
$COMPOSE restart api >/dev/null
wait_healthy api 90

pcode=$(curl -s -o /dev/null -w '%{http_code}' -m 30 -X POST -H "$AUTH" "$API/api/v1/resources/$rid/parse")
[ "$pcode" = "200" ] || fail "重启后 parse -> $pcode（对象丢失 = 存储回退内存实现）"
say "POST /resources/$rid/parse after restart -> 200"

# --- 6. 对象存储契约（真 MinIO，只读）---
# 2026-12-09 生产回归：MinIO 实现读不存在的键抛 ClientError(NoSuchKey)，而调用方
# （取回 410、教材缓存未命中走下载）只认 KeyError——教材导入整条路 500。单元测试
# 只有内存替身，全绿；真 MinIO 只在这一步的 compose 栈里出现，所以契约在这里验。
say "object store contract (real MinIO, read-only)"
$COMPOSE exec -T api python - <<'PY' || fail "对象存储契约不符（见上方输出）"
from app.core.config import get_settings
from app.storage.objectstore import make_object_store

store = make_object_store(get_settings())
kind = type(store).__name__
if kind != "MinioObjectStore":
    raise SystemExit(f"本栈的对象存储应为 MinIO 后端，实际 {kind}")
missing = "smoke/object-store-contract/never-written.bin"
try:
    store.get(missing)
except KeyError:
    pass
else:
    raise SystemExit(f"{kind}.get(不存在的键) 没有抛 KeyError——调用方的未命中分支走不到")
if store.exists(missing):
    raise SystemExit(f"{kind}.exists(不存在的键) 应为 False")
print(f"{kind}: missing key -> KeyError (get) / False (exists)")
PY
say "missing key -> KeyError (get), False (exists) on MinioObjectStore"

say "ALL SMOKE CHECKS PASSED"
