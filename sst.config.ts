/// <reference path="./.sst/platform/config.d.ts" />

export default $config({
  app(input) {
    return {
      name: "ipa-parser",
      removal: input?.stage === "production" ? "retain" : "remove",
      protect: ["production"].includes(input?.stage),
      home: "aws",
    };
  },
  async run() {
    const OPENAI_API_KEY = new sst.Secret("OPENAI_API_KEY");
    
    new sst.aws.Function("IpaParser", {
      environment: {
        OPENAI_API_KEY: OPENAI_API_KEY.value,
      },
      timeout: '900 seconds',
      handler: "functions/src/main.handler",
      runtime: "python3.12",
      url: true,
    });
    
  },
});
