# GitLab Merge Request Auto-Approver

This application listens for GitLab merge request webhooks and automatically approves them based on predefined rules.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables:**
   - `GITLAB_URL`: The URL of your GitLab instance (e.g., `https://gitlab.com`).
   - `GITLAB_TOKEN`: Your personal GitLab access token with `api` scope.
   - `WEBHOOK_SECRET`: A secret token to verify webhook requests. This should be the same token you use when setting up the webhook in GitLab.

3. **Run the application:**
   ```bash
   python main.py
   ```

## GitLab Webhook Configuration

1. In your GitLab project, go to **Settings > Webhooks**.
2. **URL:** Enter the URL where the application is running, followed by `/webhook` (e.g., `http://your-server.com:5000/webhook`).
3. **Secret Token:** Enter the same secret token you set in the `WEBHOOK_SECRET` environment variable.
4. **Trigger:** Select **Merge request events**.
5. Click **Add webhook**.

## Approval and Rejection Rules

- To **approve** a merge request, include `[AUTO-APPROVE]` in the title.
- To **reject** a merge request, include `[AUTO-REJECT]` in the title. This will close the merge request.

You can modify the `process_merge_request` function in `main.py` to implement your own approval and rejection logic.
