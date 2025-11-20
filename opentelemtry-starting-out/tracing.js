// tracing.js
'use strict';
const { diag, DiagConsoleLogger, DiagLogLevel } = require('@opentelemetry/api');
diag.setLogger(new DiagConsoleLogger(), DiagLogLevel.ERROR);

const { NodeSDK } = require('@opentelemetry/sdk-node');
const { ZipkinExporter } = require('@opentelemetry/exporter-zipkin');
const { getNodeAutoInstrumentations } = require('@opentelemetry/auto-instrumentations-node');

const sdk = new NodeSDK({
  traceExporter: new ZipkinExporter({
    url: 'http://localhost:9411/api/v2/spans',
    serviceName: 'getting-started',
  }),
  instrumentations: [getNodeAutoInstrumentations()],
});

// wrap start in an async IIFE so you can await it
(async () => {
  try {
    await sdk.start();
    console.log('Tracing initialized');
  } catch (err) {
    console.error('Error starting tracing', err);
  }
})();

process.on('SIGTERM', async () => {
  try {
    await sdk.shutdown();
    console.log('Tracing terminated');
  } catch (err) {
    console.error('Error shutting down tracing', err);
  } finally {
    process.exit(0);
  }
});
