# remove-pdf-pwd
A small Python tool for removing a known password from a PDF and writing an
unencrypted copy.

## Install

```powershell
cd remove-pdf-pwd
pip install -r requirements.txt
```

## Use

Run with file name and password:

```powershell
python remove_pdf_password.py "..\example.pdf" "123456"
```

Or run interactively:

```powershell
python remove_pdf_password.py
```

The default output is saved next to the source PDF as:

```text
<source-name>_decrypted.pdf
```

If that file already exists, the tool creates a numbered file such as
`<source-name>_decrypted_2.pdf` unless `--overwrite` is used.

Optional output path:

```powershell
python remove_pdf_password.py "..\example.pdf" "123456" -o "..\example_unlocked.pdf"
```
