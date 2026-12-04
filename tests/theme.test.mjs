import test from "node:test";
import assert from "node:assert/strict";

import {
  themeForTime,
  greetingForTime,
  THEME_CONFIG,
  THEME_PREFERENCE_KEY,
  THEME_PREFERENCE_VALUES,
  normalizeThemePreference,
  resolveThemePreference,
} from "../planner/static/planner/theme.mjs";

test("theme boundaries map to the approved periods", () => {
  assert.equal(themeForTime("04:59"), "evening");
  assert.equal(themeForTime("05:00"), "morning");
  assert.equal(themeForTime("11:59"), "morning");
  assert.equal(themeForTime("12:00"), "afternoon");
  assert.equal(themeForTime("16:59"), "afternoon");
  assert.equal(themeForTime("17:00"), "evening");
});

test("greetings and palettes match the approved themes", () => {
  assert.equal(greetingForTime("05:00"), "Good morning!");
  assert.equal(greetingForTime("12:00"), "Good afternoon!");
  assert.equal(greetingForTime("17:00"), "Good evening!");
  assert.deepEqual(THEME_CONFIG.morning.palette, ["peach", "gold", "orange"]);
  assert.deepEqual(THEME_CONFIG.afternoon.palette, ["sky blue", "turquoise", "fresh accents"]);
  assert.deepEqual(THEME_CONFIG.evening.palette, ["deep purple", "indigo", "glowing accents"]);
});

test("appearance preferences accept only implemented themes and Automatic follows local time", () => {
  assert.deepEqual(THEME_PREFERENCE_VALUES, ["auto", "morning", "afternoon", "evening"]);
  assert.equal(normalizeThemePreference("not-a-theme"), "auto");
  assert.equal(resolveThemePreference("morning", "23:00"), "morning");
  assert.equal(resolveThemePreference("auto", "04:59"), "evening");
  assert.equal(resolveThemePreference("auto", "12:00"), "afternoon");
  assert.equal(THEME_PREFERENCE_KEY, "smart-student-planner:theme-preference");
});

test("settings selector saves theme choices and keeps greetings tied to local time", async () => {
  const previousWindow = globalThis.window;
  const previousDocument = globalThis.document;
  const storage = new Map([[THEME_PREFERENCE_KEY, "morning"]]);
  const listeners = {};
  const select = {
    value: "",
    addEventListener(eventName, callback) { listeners[eventName] = callback; },
  };
  const status = { textContent: "" };
  const greeting = { textContent: "" };
  const elements = {
    "theme-preference": select,
    "theme-save-status": status,
    greeting,
  };
  globalThis.window = {
    localStorage: {
      getItem(key) { return storage.get(key) ?? null; },
      setItem(key, value) { storage.set(key, value); },
    },
    setInterval() { return 1; },
  };
  globalThis.document = {
    body: { dataset: {} },
    hidden: false,
    getElementById(id) { return elements[id] ?? null; },
    addEventListener() {},
  };

  try {
    await import(`../planner/static/planner/theme.mjs?settings-test=${Date.now()}`);
    assert.equal(select.value, "morning");
    assert.equal(document.body.dataset.theme, "morning");

    select.value = "evening";
    listeners.change();
    assert.equal(storage.get(THEME_PREFERENCE_KEY), "evening");
    assert.equal(document.body.dataset.theme, "evening");
    assert.equal(greeting.textContent, greetingForTime(new Date()));
    assert.match(status.textContent, /saved in this browser/i);

    select.value = "auto";
    listeners.change();
    assert.equal(storage.get(THEME_PREFERENCE_KEY), "auto");
    assert.equal(document.body.dataset.theme, themeForTime(new Date()));
  } finally {
    if (previousWindow === undefined) delete globalThis.window;
    else globalThis.window = previousWindow;
    if (previousDocument === undefined) delete globalThis.document;
    else globalThis.document = previousDocument;
  }
});
