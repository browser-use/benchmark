"""Run the V2 findings judge with Bedrock Converse and the task's full schema."""

import asyncio
import json
import os

from browser_use.llm.aws.serializer import AWSBedrockMessageSerializer
from browser_use.llm.schema import SchemaOptimizer
from browser_use.llm.views import ChatInvokeCompletion

BEDROCK_PREFIX = "amazon-bedrock/"


class BedrockFindingsJudge:
    # Converse counts screenshots and file deliverables together.
    max_images = 20
    max_completion_tokens = 32768

    def __init__(self, model, reasoning_effort):
        try:
            import boto3
            from botocore.config import Config
        except ImportError as exc:
            raise ValueError(
                "Install Bedrock support with uv sync --extra bedrock"
            ) from exc

        session = boto3.Session(region_name=os.environ.get("AWS_REGION"))
        if not session.region_name:
            raise ValueError("Configure an AWS region for the Bedrock judge")
        if (
            not os.getenv("AWS_BEARER_TOKEN_BEDROCK")
            and session.get_credentials() is None
        ):
            raise ValueError("Configure AWS credentials for the Bedrock judge")
        self.model = model
        self.reasoning_effort = reasoning_effort
        self.client = session.client(
            "bedrock-runtime",
            config=Config(
                read_timeout=300, retries={"mode": "standard", "total_max_attempts": 3}
            ),
        )
        self.base_url = self.client.meta.endpoint_url

    async def ainvoke(self, messages, output_format):
        content, system = AWSBedrockMessageSerializer.serialize_messages(messages)
        # Use the same strict schema (including each task's item enum) as the OpenAI judge.
        schema = SchemaOptimizer.create_optimized_json_schema(output_format)
        output = {
            "textFormat": {
                "type": "json_schema",
                "structure": {
                    "jsonSchema": {"name": "agent_output", "schema": json.dumps(schema)}
                },
            }
        }
        if self.reasoning_effort != "none":
            output["effort"] = self.reasoning_effort
        response = await asyncio.to_thread(
            self.client.converse,
            modelId=self.model,
            messages=content,
            system=system,
            inferenceConfig={"maxTokens": self.max_completion_tokens},
            outputConfig=output,
        )
        if response.get("stopReason") != "end_turn":
            raise ValueError(
                f"Bedrock judge did not finish: {response.get('stopReason')}"
            )
        text = "".join(
            part["text"]
            for part in response["output"]["message"]["content"]
            if "text" in part
        )
        return ChatInvokeCompletion(
            completion=output_format.model_validate_json(text),
            usage=None,
            stop_reason=response["stopReason"],
        )
