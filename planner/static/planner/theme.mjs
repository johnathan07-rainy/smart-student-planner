export const THEME_CONFIG = {
  morning: {
    greeting: "Good morning!",
    palette: ["peach", "gold", "orange"],
  },
  afternoon: {
    greeting: "Good afternoon!",
    palette: ["sky blue", "turquoise", "fresh accents"],
  },
  evening: {
    greeting: "Good evening!",
    palette: ["deep purple", "indigo", "glowing accents"],
  },
};

export const THEME_PREFERENCE_KEY = "smart-student-planner:theme-preference";
export const THEME_PREFERENCE_VALUES = ["auto", ...Object.keys(THEME_CONFIG)];

let memoryPreference = "auto";

export function themeForTime(dateOrHour) {
  let hour;
  if (dateOrHour instanceof Date) {
    hour = dateOrHour.getHours();
  } else if (typeof dateOrHour === "number") {
    hour = dateOrHour;
  } else if (typeof dateOrHour === "string" && /^\d{1,2}:\d{2}$/.test(dateOrHour)) {
    hour = Number(dateOrHour.split(":")[0]);
  } else {
    throw new TypeError("A Date, hour number, or HH:MM string is required");
  }

  if (hour >= 5 && hour < 12) return "morning";
  if (hour >= 12 && hour < 17) return "afternoon";
  return "evening";
}

export function greetingForTime(dateOrHour) {
  return THEME_CONFIG[themeForTime(dateOrHour)].greeting;
}

export const getThemeForTime = themeForTime;

export function normalizeThemePreference(value) {
  return THEME_PREFERENCE_VALUES.includes(value) ? value : "auto";
}

export function resolveThemePreference(preference, dateOrHour) {
  const normalized = normalizeThemePreference(preference);
  return normalized === "auto" ? themeForTime(dateOrHour) : normalized;
}

export function readThemePreference() {
  try {
    memoryPreference = normalizeThemePreference(window.localStorage.getItem(THEME_PREFERENCE_KEY));
  } catch {
    // Keep the current in-memory selection if browser storage is unavailable.
  }
  return memoryPreference;
}

export function saveThemePreference(value) {
  if (!THEME_PREFERENCE_VALUES.includes(value)) return false;
  memoryPreference = value;
  try {
    window.localStorage.setItem(THEME_PREFERENCE_KEY, value);
    return true;
  } catch {
    return false;
  }
}

function applyTheme(theme, date) {
  document.body.dataset.theme = theme;
  const greeting = THEME_CONFIG[themeForTime(date)].greeting;
  const heading = document.getElementById("greeting");
  if (heading) heading.textContent = greeting;
  return theme;
}

export function applyLocalTimeTheme(date = new Date()) {
  return applyTheme(themeForTime(date), date);
}

export function applyPreferredTheme(date = new Date(), preference = readThemePreference()) {
  return applyTheme(resolveThemePreference(preference, date), date);
}

if (typeof document !== "undefined") {
  const themePreferenceSelect = document.getElementById("theme-preference");
  const themePreferenceStatus = document.getElementById("theme-save-status");
  const selectedPreference = readThemePreference();
  if (themePreferenceSelect) {
    themePreferenceSelect.value = selectedPreference;
    themePreferenceSelect.addEventListener("change", () => {
      const saved = saveThemePreference(themePreferenceSelect.value);
      applyPreferredTheme(new Date(), themePreferenceSelect.value);
      if (themePreferenceStatus) {
        themePreferenceStatus.textContent = saved
          ? "Theme preference saved in this browser. Your greeting still follows local time."
          : "Theme applied for this visit, but browser storage is unavailable so it could not be saved.";
      }
    });
  }
  applyPreferredTheme();
  window.setInterval(() => applyPreferredTheme(), 15_000);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) applyPreferredTheme();
  });
}
