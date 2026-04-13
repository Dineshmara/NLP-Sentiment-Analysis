# AWS Deployment Guide

Follow these steps in order.

This project has:

- `frontend/` -> React app
- `backend/` -> FastAPI app

Deploy them like this:

- Frontend -> AWS Amplify
- Backend -> AWS ECS Fargate

## Step 1. Test the backend locally

Open terminal.

Run:

```bash
cd /Users/gaajarlasheshugoud/Desktop/Projects/nlp-sentiment
source backend/venv/bin/activate
uvicorn backend.app:app --reload
```

Open this URL in browser:

```text
http://127.0.0.1:8000/docs
```

If this page opens, backend is working.

## Step 2. Test the frontend locally

Open a new terminal.

Run:

```bash
cd /Users/gaajarlasheshugoud/Desktop/Projects/nlp-sentiment/frontend
npm install
npm run dev
```

Open this URL in browser:

```text
http://localhost:5173
```

If this page opens, frontend is working.

## Step 3. Push the code to GitHub

Push the full project to your GitHub repository.

Do not commit:

- `backend/venv`
- `frontend/node_modules`

## Step 4. Create an ECR repository

1. Login to AWS Console.
2. Search for `ECR`.
3. Open `Amazon Elastic Container Registry`.
4. Click `Create repository`.
5. Choose `Private`.
6. Repository name:

```text
nlp-sentiment-backend
```

7. Click `Create repository`.
8. Copy the repository URI.

It will look like:

```text
123456789012.dkr.ecr.ap-south-1.amazonaws.com/nlp-sentiment-backend
```

## Step 5. Build the backend Docker image

Go to project root.

Run:

```bash
cd /Users/gaajarlasheshugoud/Desktop/Projects/nlp-sentiment
docker build -t nlp-sentiment-backend .
```

Wait until the image is built successfully.

## Step 6. Login Docker to ECR

Replace:

- `<region>` with your AWS region
- `<account-id>` with your AWS account id

Run:

```bash
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com
```

Example:

```bash
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.ap-south-1.amazonaws.com
```

## Step 7. Tag the Docker image

Run:

```bash
docker tag nlp-sentiment-backend:latest <account-id>.dkr.ecr.<region>.amazonaws.com/nlp-sentiment-backend:latest
```

Example:

```bash
docker tag nlp-sentiment-backend:latest 123456789012.dkr.ecr.ap-south-1.amazonaws.com/nlp-sentiment-backend:latest
```

## Step 8. Push the image to ECR

Run:

```bash
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/nlp-sentiment-backend:latest
```

Example:

```bash
docker push 123456789012.dkr.ecr.ap-south-1.amazonaws.com/nlp-sentiment-backend:latest
```

## Step 9. Create the ECS cluster

1. In AWS Console, search for `ECS`.
2. Open `Amazon Elastic Container Service`.
3. Click `Clusters`.
4. Click `Create cluster`.
5. Select `Networking only` or `Fargate` option if shown.
6. Cluster name:

```text
nlp-sentiment-cluster
```

7. Click `Create`.

## Step 10. Create the ECS task definition

1. In ECS, open `Task definitions`.
2. Click `Create new task definition`.
3. Choose `FARGATE`.
4. Click `Next step`.

Fill these values:

- Task Definition Name:

```text
nlp-sentiment-task
```

- Task Role: leave default if you do not need one yet
- Task Execution Role: create/select the default ECS execution role
- Operating system: `Linux`
- CPU: `0.5 vCPU`
- Memory: `1 GB`

In container section:

- Container name:

```text
nlp-sentiment-backend
```

- Image:

```text
<your-ecr-image-uri>
```

- Port mappings:

```text
8000
```

In environment variables, add:

- Key:

```text
ALLOWED_ORIGINS
```

- Value:

```text
http://localhost:5173
```

Click `Create`.

## Step 11. Create the ECS service

1. Open your cluster.
2. Click `Create`.
3. Choose `Service`.
4. Launch type: `FARGATE`
5. Task Definition: select `nlp-sentiment-task`
6. Service name:

```text
nlp-sentiment-service
```

7. Number of tasks:

```text
1
```

8. In networking:
- choose your VPC
- choose subnets
- assign public IP: `ENABLED`

9. In load balancing:
- choose `Application Load Balancer`
- create a new load balancer if needed
- container to load balance: port `8000`

10. Click `Create service`.

Wait until service status becomes healthy.

## Step 12. Get the backend URL

Open the load balancer DNS name or public service URL.

Test:

```text
http://<backend-url>/docs
http://<backend-url>/health
```

If both open, backend deployment is working.

## Step 13. Create the Amplify app

1. In AWS Console, search for `Amplify`.
2. Open `AWS Amplify`.
3. Click `Host web app`.
4. Choose `GitHub`.
5. Authorize GitHub if asked.
6. Select your repository.
7. Select your branch.
8. Click `Next`.

Amplify should detect the `amplify.yml` file from the repo root.

## Step 14. Add Amplify environment variable

Before final deploy, add this environment variable:

- Name:

```text
VITE_API_BASE_URL
```

- Value:

```text
http://<backend-url>
```

Then click `Next` and `Save and deploy`.

Wait for Amplify deployment to finish.

## Step 15. Copy the Amplify frontend URL

After deployment, Amplify gives you a frontend URL.

It will look like:

```text
https://main.xxxxxx.amplifyapp.com
```

Copy this URL.

## Step 16. Update ECS CORS setting

Go back to ECS task definition or ECS service environment variables.

Update:

- Key:

```text
ALLOWED_ORIGINS
```

- Value:

```text
https://main.xxxxxx.amplifyapp.com
```

If you want both local frontend and Amplify frontend to work, use:

```text
http://localhost:5173,https://main.xxxxxx.amplifyapp.com
```

Deploy the new task definition revision and restart the ECS service.

## Step 17. Final test

Open the Amplify frontend URL.

Test:

1. Status section should load
2. Single prediction should work
3. Batch prediction should work
4. Training should work

## Step 18. If frontend cannot call backend

Check these first:

1. `VITE_API_BASE_URL` is correct in Amplify
2. `ALLOWED_ORIGINS` is correct in ECS
3. ECS service is running
4. ECS load balancer is public
5. `/health` works on backend URL

## Step 19. Recommended next improvements

After first deployment is working:

1. Move `sentiment_model.pkl` to S3
2. Add custom domain
3. Add HTTPS using ACM
4. Add CloudWatch logs
5. Add health checks and monitoring
