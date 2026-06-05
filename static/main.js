document.addEventListener("DOMContentLoaded", function () {
  const button = document.getElementById("themeToggle");
  const currentTheme = localStorage.getItem("financeTheme");
  if (currentTheme === "dark") {
    document.body.classList.add("dark");
  }
  if (button) {
    button.addEventListener("click", function () {
      document.body.classList.toggle("dark");
      const theme = document.body.classList.contains("dark") ? "dark" : "light";
      localStorage.setItem("financeTheme", theme);
    });
  }
});
