Prompt Generator:

### Input

- Accept path to `config.json`.
- Load configurations from the specified file.

### Load System

- Load folders paths.
- Recursivly load all json files in both folders and combine this data to be available in app.

### Active prompt

- Identify prompt matching the active name.
- Generate content only for the active prompt.

### Script output

- Generate `prompt.md` at the configured output path.
- Preserve section order.
- Use section titles as markdown headings.
- Depending on `path` flag print relative file path or skip it.
- Wrap file contents in markdown code blocks when `block` is `true`.
- Output plain file contents when `block` is `false`.
- Separate multiple files within a section.
- Preserve file content without modifications.

### Validation

- Reject missing or invalid configuration files.
- Reject missing active prompts.
- Reject missing or inaccessible referenced files.
- Reject missing or invalid output paths.
