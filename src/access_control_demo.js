// Run via: docker exec -i mongo-bench mongosh -u admin -p admin123 --authenticationDatabase admin < src/access_control_demo.js

use olist_bench

// 1. Create a read-only user (least privilege)
db.createUser({
  user: "readonly_user",
  pwd: "readonly123",
  roles: [ { role: "read", db: "olist_bench" } ]
})

// 2. Field-level redaction view on embedded (hide payment details)
db.createView("orders_embedded_public", "orders_embedded", [
  { $project: {
      "order_id": 1,
      "order_status": 1,
      "customer.customer_city": 1,
      "items.product_id": 1,
      "payments": 0,     // hide payment info
      "reviews": 0
  }}
])

// 3. Equivalent view on referenced (join required)
db.createView("orders_ref_public", "orders_ref", [
  { $project: { "order_id": 1, "order_status": 1, "customer_id": 1 } }
])

print("Users:");
printjson(db.getUsers());
print("Views:");
printjson(db.getCollectionNames().filter(n => n.includes("public")));
