import { createRequire } from 'node:module';
import { realpathSync } from 'node:fs';
import { defineConfig, type Plugin, type UserConfig } from 'vite';
import path from 'path';

const require = createRequire(import.meta.url);
const motionCanvasModule = require('@motion-canvas/vite-plugin') as typeof import('@motion-canvas/vite-plugin');
const motionCanvas = motionCanvasModule.default;
const ffmpegPlugin = (require('@motion-canvas/ffmpeg') as { default: () => Plugin }).default;

function restrictEditorWrites(plugins: Plugin[]): Plugin[] {
  const sourceRoot = path.resolve(__dirname, 'src');
  const isFileName = (value: unknown): value is string =>
    typeof value === 'string' && /^[\w .-]+$/u.test(value) && !/[. ]$/.test(value);

  return plugins.map(plugin => {
    const configure = plugin.configureServer;
    if (typeof configure !== 'function' || ![
      'motion-canvas:meta', 'motion-canvas:exporter', 'motion-canvas/ffmpeg',
    ].includes(plugin.name)) return plugin;

    return {
      ...plugin,
      configureServer(server) {
        const original = server.ws.on;
        const subscribe = original.bind(server.ws);
        const ws = server.ws;
        ws.on = ((event: string, listener: (...args: any[]) => void) =>
          subscribe(event, (message, client) => {
            if (!message || typeof message !== 'object') return;
            if (event === 'motion-canvas:meta') {
              if (typeof message.source !== 'string' || path.extname(message.source) !== '.meta') return;
              let realSource: string;
              try {
                realSource = realpathSync(message.source);
              } catch {
                return;
              }
              const relative = path.relative(sourceRoot, realSource);
              if (!relative || relative.startsWith('..') || path.isAbsolute(relative)) return;
              if (process.env.VITE_RENDER_NAME) {
                client.send('motion-canvas:meta-ack', {source: message.source});
                return;
              }
            } else if (event === 'motion-canvas:export') {
              if (!isFileName(message.name) || !Array.isArray(message.subDirectories) ||
                  !message.subDirectories.every(isFileName)) return;
            } else if (event === 'motion-canvas/ffmpeg') {
              if (!['start', 'handleFrame', 'end'].includes(message.method)) return;
              if (message.method === 'start' && !isFileName(message.data?.name)) return;
            }
            listener(message, client);
          })) as typeof ws.on;

        try {
          return configure.call(this, server);
        } finally {
          ws.on = original;
        }
      },
    };
  });
}

// Post-plugin to ensure esbuild config with jsxFactory/jsxFragment is applied after motion-canvas projectsPlugin
const fixJsxConfig = (): Plugin => ({
  name: 'fix-jsx-config',
  enforce: 'post',
  config(config: UserConfig) {
    // Override esbuild config to include jsxFactory and jsxFragment
    return {
      esbuild: {
        ...config.esbuild,
        jsx: 'automatic',
        jsxImportSource: '@motion-canvas/2d/lib',
        jsxFactory: 'jsx',
        jsxFragment: 'Fragment',
      },
      optimizeDeps: {
        ...config.optimizeDeps,
        esbuildOptions: {
          ...config.optimizeDeps?.esbuildOptions,
          jsx: 'automatic',
          jsxImportSource: '@motion-canvas/2d/lib',
          jsxFactory: 'jsx',
          jsxFragment: 'Fragment',
        },
      },
    };
  },
});

export default defineConfig({
  plugins: [
    ...restrictEditorWrites([...motionCanvas({
      project: './src/project.ts',
      output: process.env.MOTION_CANVAS_OUTPUT_DIR || './output',
      buildForEditor: true,
    }), ffmpegPlugin()]),
    fixJsxConfig(),
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
      '@brand': path.resolve(__dirname, './brand'),
      '@content': path.resolve(__dirname, './content'),
      '@assets': path.resolve(__dirname, './assets'),
      '@avatar': path.resolve(__dirname, './src/avatar'),
      '@components': path.resolve(__dirname, './src/components'),
    },
  },
  server: {
    port: 9000,
    host: '127.0.0.1',
    open: true,
  },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
    target: 'es2022',
    minify: 'esbuild',
  },
  esbuild: {
    jsx: 'automatic',
    jsxImportSource: '@motion-canvas/2d/lib',
    jsxFactory: 'jsx',
    jsxFragment: 'Fragment',
  },
  optimizeDeps: {
    esbuildOptions: {
      jsx: 'automatic',
      jsxImportSource: '@motion-canvas/2d/lib',
      jsxFactory: 'jsx',
      jsxFragment: 'Fragment',
    },
    include: ['@motion-canvas/2d/lib', '@motion-canvas/core'],
  },
});
