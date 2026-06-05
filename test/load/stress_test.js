import http from "k6/http";
import { check, sleep } from "k6";
import { Trend, Rate } from "k6/metrics";

const BASE_URL    = __ENV.BASE_URL     || "http://localhost:8000";
const TEST_EMAIL  = __ENV.TEST_EMAIL   || "loadtest@test.com";
const TEST_PASS   = __ENV.TEST_PASSWORD || "password123";
const TEST_UID    = __ENV.TEST_USER_ID  || "2";
// Obtener device_token ejecutando una vez:
//   curl -X POST .../auth/pin/setup -H "x-user-id: 2" -d '{"pin":"123456"}'
const DEVICE_TOKEN = __ENV.TEST_DEVICE_TOKEN || "";
const PIN          = __ENV.TEST_PIN          || "123456";

const HAS_PIN = DEVICE_TOKEN !== "";

export const options = {
  scenarios: {
    login: {
      executor: "ramping-vus",
      startVUs: 0,
      stages: [
        { duration: "30s", target: 10  }, // warm up
        { duration: "1m",  target: 50  }, // carga normal
        { duration: "1m",  target: 100 }, // stress
        { duration: "30s", target: 0   }, // bajada
      ],
      gracefulRampDown: "10s",
      tags: { scenario: "login" },
    },
    ...(HAS_PIN && {
      pin_login: {
        executor: "ramping-vus",
        startVUs: 0,
        stages: [
          { duration: "30s", target: 5  },
          { duration: "1m",  target: 30 },
          { duration: "1m",  target: 60 },
          { duration: "30s", target: 0  },
        ],
        gracefulRampDown: "10s",
        tags: { scenario: "pin_login" },
        exec: "pinLoginScenario",
      },
    }),
  },
  thresholds: {
    // El hashing con argon2 es CPU-bound e intencionalmente lento para
    // resistir ataques de fuerza bruta. Bajo 100 VUs concurrentes en un
    // servidor de 1 CPU (ej. Render free tier), p95 ronda los 2s.
    // En infraestructura con múltiples CPUs este valor baja proporcionalmente.
    "http_req_duration{scenario:login}":     ["p(95)<3000"],
    ...(HAS_PIN && {
      "http_req_duration{scenario:pin_login}": ["p(95)<3000"],
    }),
    http_req_failed: ["rate<0.01"],
  },
};

const loginDuration    = new Trend("login_duration", true);
const pinLoginDuration = new Trend("pin_login_duration", true);
const errorRate        = new Rate("errors");

// Escenario principal: POST /auth/login → GET /users/me
export default function () {
  const loginRes = http.post(
    `${BASE_URL}/auth/login`,
    JSON.stringify({ email: TEST_EMAIL, password: TEST_PASS }),
    { headers: { "Content-Type": "application/json" } }
  );

  const loginOk = check(loginRes, {
    "login status 200":         (r) => r.status === 200,
    "login tiene access_token": (r) => r.json("access_token") !== undefined,
  });
  errorRate.add(!loginOk);
  loginDuration.add(loginRes.timings.duration);

  if (!loginOk) { sleep(1); return; }

  sleep(0.5);

  const meRes = http.get(`${BASE_URL}/users/me`, {
    headers: { "x-user-id": TEST_UID },
  });
  check(meRes, { "me status 200": (r) => r.status === 200 });

  sleep(1);
}

// Escenario PIN login: POST /auth/pin/login
export function pinLoginScenario() {
  const res = http.post(
    `${BASE_URL}/auth/pin/login`,
    JSON.stringify({ device_token: DEVICE_TOKEN, pin: PIN }),
    { headers: { "Content-Type": "application/json" } }
  );

  const ok = check(res, {
    "pin login status 200":         (r) => r.status === 200,
    "pin login tiene access_token": (r) => r.json("access_token") !== undefined,
  });
  errorRate.add(!ok);
  pinLoginDuration.add(res.timings.duration);

  sleep(1);
}
