# Z-Axis

## Architecture and current behavior

main.py serves FastAPI. api/routes.py coordinates background removal and mesh generation. zaxis-web renders the resulting GLB in a React viewport.

## Interfaces, data and deployment

GET /health checks the backend. POST /api/v1/generate-mesh accepts an image. Configure the selected provider locally and serve the Vite client separately. Treat storage as private working data.

## Troubleshooting

For a blank viewport inspect the GLB response and browser network errors first. Check HF_SPACE_ID or TRIPO3D_API_URL only after validating the upload.

## Next validation

Test a small transparent image and a rejected input with a mocked provider.

## Local workflow

Run `make help` at the repository root for the available commands. Use `make doctor` to check prerequisites and `make check` for local validation. A source backup made with `make backup` includes committed Git history only. Keep separate copies of uncommitted files and private runtime data.
