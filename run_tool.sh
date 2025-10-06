#!/bin/bash
set -euo pipefail

HOST="a75a3ebb7741.ngrok-free.app"
TOKEN="eyJhbGciOiJSUzI1NiIsImtpZCI6InNua185MTYxNjc0NTc2ODM1NjYxMiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJodHRwczovL2tnZW50cy5zY2FsZWtpdC5kZXYiLCJzdWIiOiJza2NfOTE2MTY3NDYwMzY3OTIwNjgiLCJhdWQiOlsic2tjXzkxNjE2NzQ2MDM2NzkyMDY4Il0sImV4cCI6MTc1OTQyOTE4OSwiaWF0IjoxNzU5MzQyNzg5LCJuYmYiOjE3NTkzNDI3ODksImNsaWVudF9pZCI6InNrY185MTYxNjc0NjAzNjc5MjA2OCIsImp0aSI6InRrbl85MjczNzA0OTkzNjc4OTc2MiJ9.NghAUVDz8q3FiNS1igFq5PQmIuH40Wf61QjdDzty1Dq7R1RHQuMUI6EEamxYiHuzo7TdlKFk0a05SOUcN-H6v_0mgebwic_FaiBsxYUEhyDBbfsJt6Mhgytjmmy8k_fOlgZqtg_riVT2QUWWV8Re71hzALgeALn99TYRsUF40d740KeX-ud7mbKm8vOmofNt-XHfS0rOfbpa6P3m0YPSpVhYwMbk6a7rgVJ-dvOWZFFBKL3HP0WqSkU5sUUQ3fMMa22m6Cntgz5MbVUP1tK_gJAzw4W5MAZ_7NpExY_4ha887jkn70wZuS6H1N-DAVQN9c1nxAI7XdUEczAk_pz91Q"

# Step 1: Get session ID from headers
HEADERS=$(curl -i -s -o /dev/null \
  -H "Accept: application/json, text/event-stream" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"method":"tools/list","params":{}}' \
  "https://$HOST/mcp")

echo "$HEADERS"

# SESSION_ID=$(echo "$HEADERS" | grep -i 'mcp-session-id:' | awk -F': ' '{print $2}' | tr -d '\r\n')
# echo "SESSION_ID=$SESSION_ID"

# # Step 2: List tools and extract first tool name
# TOOL_NAME=$(curl -s -N \
#   -H "Accept: application/json, text/event-stream" \
#   -H "Authorization: Bearer $TOKEN" \
#   -H "Content-Type: application/json" \
#   -H "mcp-session-id: $SESSION_ID" \
#   -d '{"method":"tools/list","params":{}}' \
#   "https://$HOST/mcp" \
#   | sed -n 's/^data: //p' \
#   | jq -r '.tools[0].name')

# echo "TOOL_NAME=$TOOL_NAME"

# # Step 3: Call the tool
# curl -s -N \
#   -H "Accept: application/json, text/event-stream" \
#   -H "Authorization: Bearer $TOKEN" \
#   -H "Content-Type: application/json" \
#   -H "mcp-session-id: $SESSION_ID" \
#   -d "{\"method\":\"tools/call\",\"params\":{\"name\":\"$TOOL_NAME\",\"arguments\":{\"ticker\":\"AAPL\"},\"_meta\":{\"progressToken\":0}}}" \
#   "https://$HOST/mcp" \
#   | sed -n 's/^data: //p' \
#   | jq -r '.structuredContent.result'
