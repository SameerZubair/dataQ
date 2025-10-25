from flask import Flask, request
import os
import gitlab

app = Flask(__name__)

# GitLab configuration
GITLAB_URL = os.environ.get('GITLAB_URL')
GITLAB_TOKEN = os.environ.get('GITLAB_TOKEN')

# Secret token to verify webhook requests
WEBHOOK_SECRET = os.environ.get('WEBHOOK_SECRET')

gl = gitlab.Gitlab(GITLAB_URL, private_token=GITLAB_TOKEN)

@app.route('/webhook', methods=['POST'])
def webhook():
    """Receives and processes GitLab merge request webhooks."""
    # Verify the webhook secret token
    if request.headers.get('X-Gitlab-Token') != WEBHOOK_SECRET:
        return 'Unauthorized', 401

    if request.is_json:
        data = request.get_json()
        print("Received webhook data:")
        print(data)

        if data.get('object_kind') == 'merge_request':
            process_merge_request(data)

        return 'Webhook received', 200
    else:
        return 'Unsupported Media Type', 415

def process_merge_request(data):
    """Processes a merge request event."""
    project_id = data['project']['id']
    mr_iid = data['object_attributes']['iid']
    title = data['object_attributes']['title']

    project = gl.projects.get(project_id)
    mr = project.mergerequests.get(mr_iid)

    if '[AUTO-APPROVE]' in title:
        print(f"Approving merge request {mr_iid} in project {project_id}")
        mr.approve()
    elif '[AUTO-REJECT]' in title:
        print(f"Rejecting merge request {mr_iid} in project {project_id}")
        # Note: GitLab API doesn't have a direct "reject" button.
        # Closing the MR is a common way to signify rejection.
        mr.state_event = 'close'
        mr.save()
    else:
        print(f"No action rule met for merge request {mr_iid} in project {project_id}")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
