from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import re

app = FastAPI()

# Dart identifier pattern: starts with [a-zA-Z_], followed by [a-zA-Z0-9_]*
_DART_IDENTIFIER_RE = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_]*$')


def _validate_identifiers(class_name: str, variable_name: str) -> None:
    """Validate that class_name and variable_name are valid Dart identifiers."""
    if not _DART_IDENTIFIER_RE.match(class_name):
        raise HTTPException(
            status_code=422,
            detail=f"Invalid class_name '{class_name}': must be a valid Dart identifier "
                  f"(starting with a letter or underscore, followed by letters, digits, or underscores).",
        )
    if not _DART_IDENTIFIER_RE.match(variable_name):
        raise HTTPException(
            status_code=422,
            detail=f"Invalid variable_name '{variable_name}': must be a valid Dart identifier "
                  f"(starting with a letter or underscore, followed by letters, digits, or underscores).",
        )


@app.get("/")
def root():
    return {"message": "Hello"}


@app.post("/generate")
async def generate(request: Request):
    data = await request.json()
    class_name = data.get("class_name", "")
    variable_name = data.get("variable_name", "")
    initial_text = data.get("initial_text")  # optional, may be None
    read_only = data.get("read_only", False)  # optional boolean, default False

    _validate_identifiers(class_name, variable_name)

    # Build the initState assignment for the controller
    if initial_text is not None:
        init_assignment = f"    {variable_name} = TextEditingController(text: '{initial_text}');"
    else:
        init_assignment = f"    {variable_name} = TextEditingController();"

    # Dart boolean literal: lowercase true/false
    read_only_dart = "true" if read_only else "false"

    # Generate Dart code
    code = f'''import 'package:flutter/material.dart';
import 'package:flutter services.dart';

class {class_name} extends StatefulWidget {{
  @override
  _${class_name}State createState() => _${class_name}State();
}}

class _${class_name}State extends State<{class_name}> {{
  TextEditingController {variable_name};
  
  @override
  void initState() {{
    super.initState();
    {init_assignment}
  }}
  
  @override
  void dispose() {{
    {variable_name}.dispose();
    super.dispose();
  }}
  
  @override
  void debugFillProperties(DiagnosticPropertiesBuilder properties) {{
    super.debugFillProperties(properties);
    properties.add(DiagnosticsProperty('{variable_name}', {variable_name}));
  }}
  
  @override
  Widget build(BuildContext context) {{
    return TextField(controller: {variable_name}, readOnly: {read_only_dart});
  }}
}}
'''

    return JSONResponse(content={"generated_code": code})
