# Brotli Support

Drogon supports out of the box Brotli statically compressed files if it finds, next to an asset, the corresponding Brotli-compressed asset.

For instance, Drogon will search for:

```text
/path/to/asset.js.br
```

for the request:

```text
/path/to/asset.js
```

It does so by setting `br_static` to `true` by default in the `config.json` file.

If you want to dynamically compress with Brotli, you'll have to set:

```json
{
  "use_brotli": true
}
```

in `config.json`.

Users who don't intend to use Brotli static assets might want to get rid of the extra Brotli "sibling check" by setting:

```json
{
  "br_static": false
}
```

in `config.json`.
