import http from "k6/http";
import { check } from "k6";

export const options = {
  scenarios: {
    create_async_latency: {
      executor: "constant-arrival-rate",
      rate: 1000,
      timeUnit: "1s",
      duration: "10s",
      preAllocatedVUs: 200,
      maxVUs: 2000,
    },
  },
  thresholds: {
    http_req_failed: ["rate==0"],
  },
};

export default function () {
  const base = __ENV.BASE_URL || "http://localhost:8000";
  const productId = __ENV.PRODUCT_ID;
  const customerId = __ENV.CUSTOMER_ID;
  if (!productId || !customerId) {
    throw new Error("Set PRODUCT_ID and CUSTOMER_ID env vars.");
  }
  const res = http.post(
    `${base}/orders`,
    JSON.stringify({ customer_id: customerId, product_id: productId }),
    { headers: { "Content-Type": "application/json" } }
  );
  check(res, {
    "202 Accepted": (r) => r.status === 202,
    "has order_id": (r) => {
      try {
        const j = r.json();
        return !!j.order_id;
      } catch (e) {
        return false;
      }
    },
  });
}
