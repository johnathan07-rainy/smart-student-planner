const localDate = document.getElementById("local-date");
if (localDate) {
  const now = new Date();
  localDate.dateTime = now.toISOString();
  localDate.textContent = new Intl.DateTimeFormat(undefined, {
    weekday: "long",
    month: "long",
    day: "numeric",
    year: "numeric",
  }).format(now);
}
