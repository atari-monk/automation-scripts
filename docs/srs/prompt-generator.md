prompt generator

### input

- accept path to `context.json`
- accept path to `prompt.json`
- load configurations from the specified file
- combine data needed by prompt

### active prompt

- identify prompt matching the active name
- generate content only for the active prompt

### script output

- generate `prompt.md` at the configured output path
- preserve section order
- use section titles as markdown headings
- depending on `path` flag print relative file path or skip it
- wrap file contents in markdown code blocks when `block` is `true`
- output plain file contents when `block` is `false`
- separate multiple files within a section
- preserve file content without modifications

### validation

- reject missing or invalid configuration files
- reject missing active prompts
- reject missing or inaccessible referenced files
- reject missing or invalid output paths
