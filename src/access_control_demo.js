// Run via: docker exec -i mongo-bench mongosh -u admin -p admin123 --authenticationDatabase admin < src/access_control_demo.js

use olist_bench

// Drop existing user if present
try { db.dropUser("readonly_user") } catch (e) {}

// 1. Create a read-only user (least privilege)
db.createUser({
  user: "readonly_user",
  pwd: "readonly123",
  roles: [ { role: "read", db: "olist_bench" } ]
})

// Drop views if present
try { db.orders_embedded_public.drop() } catch (e) {}
try { db.orders_ref_public.drop() } catch (e) {}

// 2. Field-level redaction view on embedded
//    (inclusion-only projection: payments and reviews are simply omitted)
db.createView("orders_embedded_public", "orders_embedded", [
  { $project: {
      "order_id": 1,
      "order_status": 1,
      "customer.customer_city": 1,
      "items.product_id": 1
  }}
])

// 3. Equivalent view on referenced
db.createView("orders_ref_public", "orders_ref", [
  { $project: { "order_id": 1, "order_status": 1, "customer_id": 1 } }
])

print("Users:");
printjson(db.getUsers());
print("Views:");
printjson(db.getCollectionNames().filter(n => n.includes("public")));
