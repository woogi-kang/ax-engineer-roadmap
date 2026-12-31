# 고객이 쓰는 주소를 하나씩 불러서 상태 코드를 봐요. 주문도 1건 들어가요.
shop=http://localhost:8000
for path in / /health /products; do
  curl -s -o /dev/null -w "%{http_code}  GET  $path\n" $shop$path
done
curl -s -o /dev/null -w "%{http_code}  POST /orders\n" $shop/orders --json '{"product_id": 1}'
