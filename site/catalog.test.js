const test = require("node:test");
const assert = require("node:assert");
const { listings } = require("./catalog.js");

const version = (v, min, extra = {}) => ({ version: v, min_techo5: min, ports: [], root: false, ...extra });

test("lists each add-on at the newest live version for each device family", () => {
  const catalog = {
    serial: 7,
    addons: [
      {
        id: "eq", name: "EQ", author: "a", summary: "s", repo: "https://r",
        versions: [
          version("0.1.4", { show: "v1.6.80", spot: "v1.4.80" }),
          version("0.1.5", { dot: "v1.0.107" }, { ports: [{ proto: "udp", port: 1, why: "w" }], root: true }),
          version("0.1.6", { dot: "v1.0.110" }, { withdrawn: true }),
        ],
      },
      { id: "gone", name: "Gone", versions: [version("1.0.0", { show: "v1" })], withdrawn: true },
      { id: "none", name: "None", versions: [version("1.0.0", { show: "v1" }, { withdrawn: true })] },
    ],
  };
  assert.deepStrictEqual(listings(catalog), [
    {
      id: "eq", name: "EQ", author: "a", summary: "s", repo: "https://r", page: "https://r",
      runs: [
        { family: "Echo Show", version: "0.1.4", min: "v1.6.80" },
        { family: "Echo Spot", version: "0.1.4", min: "v1.4.80" },
        { family: "Echo Dot", version: "0.1.5", min: "v1.0.107" },
      ],
      boards: [],
      ports: [{ proto: "udp", port: 1, why: "w" }],
      root: true,
    },
  ]);
});

test("drops links that are not https", () => {
  const catalog = { addons: [{ id: "x", name: "X", repo: "javascript:alert(1)", versions: [version("1.0.0", { show: "v1" })] }] };
  const [a] = listings(catalog);
  assert.strictEqual(a.repo, undefined);
  assert.strictEqual(a.page, undefined);
});
