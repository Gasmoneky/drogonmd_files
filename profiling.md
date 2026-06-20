# Causal Profiling with Coz

With Coz you can profile two things:

- throughput
- latency

If you want to profile throughput of your application, you should switch on the `COZ_PROFILING` CMake option and include debug information in your executable with `Debug` or `RelWithDebInfo` release modes in CMake.

Doing so will include Coz progress points when serving a request.

Profiling latency is currently not supported in whole application scope, but can still be done in user code.

When you're done compiling your application with progress points included, you need to run the executable with the Coz profiler, for example:

```bash
coz run --- [path to your executable]
```

Lastly, the application needs to be stressed.

For best results you need to stress all code paths and run the profile for a good amount of time:

- 15+ minutes recommended

The final profile will be a `profile.coz` file created in the current working directory.

To view results:

- Open the profile in the official viewer, or
- Run a local copy from the official Git repository

Coz also supports scoping source files included for the profile with:

```bash
--source-scope <pattern>
```

or

```bash
-s <pattern>
```

among other options that should prove useful.

For more information checkout:

```bash
coz run --help
```

- Git repo
- Coz whitepaper
