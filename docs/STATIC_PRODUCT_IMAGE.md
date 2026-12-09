# Publish a product image

A product opts in by calling `publish-product-image.yml` after its own successful CI on a default-branch push. CI builds the public site, tests it, runs `tar -C PUBLIC_SITE_DIRECTORY -czf "$RUNNER_TEMP/site.tar.gz" .` and uploads that file as an Actions artifact in the same run. Keep source records and private uploads outside that directory. The archive must contain regular files, directories and a root `index.html`.

```yaml
publish:
  needs: build-and-test
  permissions:
    contents: read
    packages: write
  uses: iamlordsandro/workflows/.github/workflows/publish-product-image.yml@REVIEWED_COMMIT_SHA
  with:
    site-artifact: site
```

Replace `REVIEWED_COMMIT_SHA` with the full verified provider commit. The provider checks out its own runtime at that exact revision. An upstream template release does not invoke consumers. Each consumer chooses when to adopt a different runtime revision.

The default `image-kind: static` uses the shared NGINX runtime. An application with its own API sets `image-kind: application`. The builder checks out the consumer commit, uses its root Dockerfile and adds the extracted frontend as a named Docker build context, `site`. For example, the runtime stage can use `COPY --from=site / /srv/web/`. Include locked build dependencies in the product checkout or use public pinned packages. The application must serve the compiled frontend on port 8080 and answer `GET /health/live` before connecting to its database. Product CI owns its integration tests, migrations and permission checks.

The static runtime serves the root site and `/healthz` on port 8080 as UID 101. Both image kinds carry OCI source and revision labels. The build job has read-only source access and verifies the image on an ARM64 runner. A separate job loads the tested image by artifact ID, checks its image ID and publishes it as `ghcr.io/<owner>/<product>:sha-<full-commit>`. It serializes publications within each consumer and updates `stable` only if the commit still heads the default branch. The host can resolve that channel to an immutable digest. Registry access for the product workflow uses its own GitHub token. The host's read access is configured independently.

To run the same build locally, use Python 3 and Docker:

```sh
python3 static-image/build.py site.tar.gz --image product:local \
  --source https://github.com/OWNER/PRODUCT --revision "$(git -C PRODUCT rev-parse HEAD)"
docker run --rm --cap-drop=ALL --security-opt=no-new-privileges -p 127.0.0.1:8080:8080 product:local
```
