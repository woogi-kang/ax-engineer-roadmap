// The same order sent with axios (26 of deck 107). BASE is the dev server; run by tools/demo.js in a folder with axios.
import axios from "axios";
const BASE = process.env.BASE ?? "http://localhost:3000";

const res = await axios.post(`${BASE}/api/orders`, {
  customer: "하늘",
  items: [{ menuId: 1, qty: 1 }],
});
console.log(res.status, res.data.total, res.config.headers["Content-Type"]);

try {
  await axios.post(`${BASE}/api/orders`, { customer: "", items: [] });
} catch (error) {
  console.log(error.name, error.message);
  console.log(error.response.status, error.response.data);
}
await axios.delete(`${BASE}/api/orders/${res.data.id}`);
