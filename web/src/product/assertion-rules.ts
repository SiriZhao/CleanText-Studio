import { Validator, type Schema } from "@cfworker/json-schema";
export function checkAssertions(text: string, rules: string): { rule: string; pass: boolean }[] {
  return rules.split(/\r?\n/).map((rule) => rule.trim()).filter(Boolean).map((rule) => {
    const delimiter = rule.indexOf(":");
    const match = delimiter < 0 ? rule : rule.slice(0, delimiter).trim();
    const value = delimiter < 0 ? "" : rule.slice(delimiter + 1);
    let pass = false;
    try {
      switch (match) {
        case "contains": pass = text.includes(value); break;
        case "excludes": pass = !text.includes(value); break;
        case "maxLength": pass = /^\d+$/.test(value) && Array.from(text).length <= Number(value); break;
        case "minLength": pass = /^\d+$/.test(value) && Array.from(text).length >= Number(value); break;
        case "heading": pass = text.split(/\r?\n/).some((line) => line.replace(/^#{1,6}\s+/, "") === value && line.startsWith("#")); break;
        case "equals": pass = text.trim() === value.trim(); break;
        case "json": JSON.parse(text); pass = true; break;
        case "schema": {
          if (value.length > 50_000 || text.length > 200_000) break;
          const schema: unknown = JSON.parse(value);
          if (typeof schema === "boolean" || (schema !== null && typeof schema === "object" && !Array.isArray(schema))) {
            pass = new Validator(schema as Schema | boolean, "2020-12").validate(JSON.parse(text)).valid;
          }
          break;
        }
        case "field": pass = value.split(".").reduce((item, key) => item && typeof item === "object" && Object.hasOwn(item, key) ? item[key] : undefined, JSON.parse(text)) !== undefined; break;
      }
    } catch { pass = false; }
    return { rule, pass };
  });
}
