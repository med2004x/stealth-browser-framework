$session = Invoke-RestMethod -Method Post -Uri "http://localhost:8080/sessions" -ContentType "application/json" -Body '{"profile_id":"market-intel","start_url":"https://example.test/dashboard"}'
Invoke-RestMethod -Method Post -Uri ("http://localhost:8080/sessions/{0}/actions" -f $session.session_id) -ContentType "application/json" -Body '{"action":"capture_text"}' | ConvertTo-Json -Depth 8
