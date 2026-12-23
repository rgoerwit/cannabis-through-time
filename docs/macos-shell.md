# Shell commands on macOS

The default shell is zsh, and the system tools are BSD versions. These habits prevent most failures.

## Quoting

- Background files in `docs/` have spaces in their names. Quote every path.
- zsh stops with "no matches found" when an unquoted `*`, `?` or `[` matches nothing. Quote URLs and search patterns.
- `!`, `$` and backticks stay special inside double quotes. Use single quotes, or a heredoc with a quoted delimiter such as `<<'EOF'`.
- For text with quotes, tabs or characters such as × and “ ”, write the file with an editing tool or a short Python script. Avoid `echo` and `sed`.

## zsh differences

- Unquoted variables are not split into words, so `for f in $list` runs once. Use an array.
- `status` and `path` are special variables. Pick other names.
- Interactive zsh does not treat `#` as a comment unless told to. Leave comments out of commands a person will paste.

## BSD tools and system versions

- In-place `sed` needs an argument: `sed -i '' …`.
- `grep -P` and `date -d` are GNU features. Use Python instead. `timeout` is missing on older versions of macOS.
- `make` is version 3.81. Newer features fail.
- System `python3` may be 3.9. Use `.venv/bin/python` for anything that imports the poster packages.
- The file system usually ignores case, so `Notes.md` and `notes.md` are the same file.
