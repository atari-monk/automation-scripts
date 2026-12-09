# context pack

## configuration

- Accept a JSON configuration file path as a positional CLI argument.
- Support `-h` and `--help` options.
- Configuration must contain:
  - `files`: list of full file paths.
  - `output_path`: destination Markdown file path.

## file processing

- Read all specified files using UTF-8 encoding.
- Report an error if a file does not exist or is not a regular file.
- Preserve file order and original contents.

## output

- Generate one Markdown document containing one section per file.
- Use each file's name as a level-two heading.
- Wrap file contents in fenced code blocks.
- Use language identifiers based on file extensions; leave unsupported extensions unlabelled.
- Create the output directory if necessary.
- Save the document using UTF-8 encoding.
