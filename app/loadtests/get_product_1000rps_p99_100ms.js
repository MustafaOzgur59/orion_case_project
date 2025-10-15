
import http from 'k6/http';
import { check } from 'k6';
import { Trend } from 'k6/metrics';

const latency = new Trend('get_product_latency');

export const options = {
  scenarios: {
    get_product_slo: {
      executor: 'constant-arrival-rate',
      rate: 1000,            // 1000 requests per second
      timeUnit: '1s',
      duration: '10s',       // run long enough to stabilize
      preAllocatedVUs: 400,  // tune if k6 warns about insufficient VUs
      maxVUs: 4000,
    },
  },
  thresholds: {
    http_req_failed: ['rate==0'],
    'http_req_duration{scenario:get_product_slo}': ['p(99)<100'], // ms
  },
};

export default function () {
  const base = __ENV.BASE_URL || 'http://localhost:8000';
  const productId = __ENV.PRODUCT_ID;
  if (!productId) {
    throw new Error('Set PRODUCT_ID env var, e.g. PRODUCT_ID=c7a8b9e0-...');
  }
  const res = http.get(`${base}/products/${productId}`);
  latency.add(res.timings.duration);
  check(res, { 'status is 200': (r) => r.status === 200 });
}
