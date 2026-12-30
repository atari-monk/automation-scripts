# Prompt Generator - SRS

## Master json file

- Load file `/home/atari-monk/atari-monk/project/commands/data/prompts.json`.
- This is all global prompts defined in `commands` repository.
- Load `prompts` and `contexts` from it.

## Input

- Accept path to `prompt` folder.

## Load System

- Load `.config.json` file.
- Ignore all file names starting with `_`.
- Load data json files form folder.
- Data files contain `prompts` and `contexts` or only `contexts`.

## Active prompt

- Identify prompt matching the active name.
- Generate content only for the active prompt.

## Script output

- Generate `prompt.md` at the configured output path.
- Preserve section order.
- Use section titles as markdown headings. (Remove level field)
- If there is no title or it is empty do not render title, skip it and use only file content.
- Depending on `path` flag print relative file path or skip it.
- Wrap file contents in markdown code blocks when `block` is `true`.
- Output plain file contents when `block` is `false`.
- Separate multiple files within a section.
- Preserve file content without modifications.

## Validation

- Reject missing or invalid configuration files.
- Reject missing active prompts.
- Reject missing or inaccessible referenced files.
- Reject missing or invalid output paths.

## Clipboard

- Place prompt in clipboard (ubuntu)
