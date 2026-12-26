// Generated with a host-selected Python interpreter and a single read-only project.
import { execFileSync } from "node:child_process";

const command = __STARLOTUS_COMMAND__;
export default function register(pi: any) {
  for (const [name, description, properties] of [
    ["star_search", "Find cited passages in the attached project.", {query: {type: "string"}}],
    ["star_path", "Follow directed project links.", {start: {type: "string"},
      predicates: {type: "array", items: {type: "string"}, minItems: 1, maxItems: 12}}],
    ["star_status", "Check the attached project.", {}],
  ] as const) {
    pi.registerTool({
      name, label: name, description,
      parameters: {type: "object", properties, required: Object.keys(properties), additionalProperties: false},
      async execute(_id: string, args: object) {
        const text = execFileSync(command[0], [...command.slice(1), "--tool", name],
          {input: JSON.stringify(args), encoding: "utf8", timeout: 15000, maxBuffer: 1048576});
        return {content: [{type: "text", text}], details: JSON.parse(text)};
      },
    });
  }
}
