const eslint = require("@eslint/js");
const security = require("eslint-plugin-security");

module.exports = [
  eslint.configs.recommended,
  security.configs.recommended,
  {
    files: ["html/**/*.js"],
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "script",
      globals: {
        document: "readonly",
        fetch: "readonly",
        window: "readonly"
      }
    }
  },
  {
    files: ["playwright.config.js", "tests/**/*.js"],
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "commonjs",
      globals: {
        module: "readonly",
        process: "readonly",
        require: "readonly"
      }
    }
  }
];
