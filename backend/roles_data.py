# backend/roles_data.py
"""
Defines the 6 technical role archetypes, skill weights (sum to 100),
effort estimates in hours, implicit skill relations, and curated learning
resources with portfolio mini-projects.
"""

from typing import Dict, List, Any

ROLES: Dict[str, Dict[str, Any]] = {
    "software_engineer": {
        "id": "software_engineer",
        "title": "Software Engineer (Full-Stack / Core)",
        "icon": "code",
        "description": "Designs, builds, and maintains robust, scalable web and system applications using modern software engineering practices.",
        "skills": {
            "Data Structures & Algorithms": {
                "weight": 20,
                "category": "Foundations",
                "effort_hours": 12,
                "keywords": ["data structures", "algorithms", "dsa", "leetcode", "trees", "graphs", "dynamic programming", "time complexity", "big o"],
            },
            "Python / Modern Language Core": {
                "weight": 15,
                "category": "Programming",
                "effort_hours": 10,
                "keywords": ["python", "java", "typescript", "c++", "golang", "c#", "object-oriented programming", "concurrency"],
            },
            "REST API & Web Services": {
                "weight": 15,
                "category": "Backend",
                "effort_hours": 8,
                "keywords": ["rest api", "restful api", "restful", "rest apis", "fastapi", "flask", "express", "django", "spring boot", "graphql", "crud endpoints"],
            },
            "Database Systems & SQL": {
                "weight": 15,
                "category": "Data & Storage",
                "effort_hours": 8,
                "keywords": ["sql", "postgresql", "postgres", "mysql", "sqlite", "relational database", "relational databases", "sql queries", "indexing", "joins"],
            },
            "Version Control & Git Collaboration": {
                "weight": 10,
                "category": "Workflow",
                "effort_hours": 4,
                "keywords": ["git", "github", "gitlab", "pull requests", "version control", "branching", "git flow"],
            },
            "Automated Testing & CI/CD Basics": {
                "weight": 10,
                "category": "Quality & Delivery",
                "effort_hours": 6,
                "keywords": ["unit testing", "pytest", "jest", "junit", "integration tests", "github actions", "automated testing", "ci/cd"],
            },
            "Containerization (Docker)": {
                "weight": 10,
                "category": "Infrastructure",
                "effort_hours": 8,
                "keywords": ["docker", "dockerfile", "docker-compose", "container", "containers", "containerization"],
            },
            "Web Architecture & Networking": {
                "weight": 5,
                "category": "Systems",
                "effort_hours": 6,
                "keywords": ["http", "https", "dns", "load balancing", "cors", "stateless architecture", "caching", "cookies", "jwt"],
            },
        },
    },
    "data_scientist": {
        "id": "data_scientist",
        "title": "Data Scientist",
        "icon": "bar-chart-2",
        "description": "Leverages statistical methods, machine learning, and data wrangling to uncover actionable insights and predictive capabilities.",
        "skills": {
            "Python for Data Science (Pandas, NumPy)": {
                "weight": 20,
                "category": "Data Wrangling",
                "effort_hours": 10,
                "keywords": ["pandas", "numpy", "dataframe", "data wrangling", "feature engineering", "data manipulation", "scipy"],
            },
            "Machine Learning Algorithms (Scikit-Learn)": {
                "weight": 20,
                "category": "Machine Learning",
                "effort_hours": 12,
                "keywords": ["scikit-learn", "sklearn", "random forest", "xgboost", "gradient boosting", "regression", "classification", "clustering", "cross-validation"],
            },
            "SQL & Relational Analytics": {
                "weight": 15,
                "category": "Data Access",
                "effort_hours": 8,
                "keywords": ["sql", "sql queries", "window functions", "group by", "joins", "subqueries", "aggregated analytics", "cte"],
            },
            "Statistical Analysis & Hypothesis Testing": {
                "weight": 15,
                "category": "Foundations",
                "effort_hours": 10,
                "keywords": ["statistics", "statistical analysis", "hypothesis testing", "p-value", "a/b testing", "confidence interval", "probability distributions"],
            },
            "Data Visualization & Exploratory Analysis": {
                "weight": 10,
                "category": "Visualization",
                "effort_hours": 6,
                "keywords": ["matplotlib", "seaborn", "plotly", "eda", "exploratory data analysis", "dashboard", "tableau"],
            },
            "Deep Learning Fundamentals": {
                "weight": 10,
                "category": "Advanced Modeling",
                "effort_hours": 12,
                "keywords": ["deep learning", "neural networks", "pytorch", "tensorflow", "keras", "cnn", "rnn", "transformers"],
            },
            "Model Evaluation & Metric Optimization": {
                "weight": 10,
                "category": "Validation",
                "effort_hours": 6,
                "keywords": ["f1-score", "roc-auc", "confusion matrix", "precision", "recall", "regularization", "hyperparameter tuning"],
            },
        },
    },
    "ml_engineer": {
        "id": "ml_engineer",
        "title": "Machine Learning Engineer",
        "icon": "cpu",
        "description": "Bridges the gap between research models and production deployments, focusing on scalable pipelines, latency, and MLOps.",
        "skills": {
            "Deep Learning Frameworks (PyTorch/TensorFlow)": {
                "weight": 20,
                "category": "Model Development",
                "effort_hours": 14,
                "keywords": ["pytorch", "tensorflow", "keras", "lightning", "gpu training", "cuda", "backpropagation", "loss functions"],
            },
            "Model Deployment & Production Serving": {
                "weight": 15,
                "category": "Deployment",
                "effort_hours": 10,
                "keywords": ["model serving", "triton", "torchserve", "onnx", "onnx runtime", "fastapi deployment", "model inference", "grpc"],
            },
            "MLOps & Pipeline Orchestration": {
                "weight": 15,
                "category": "MLOps",
                "effort_hours": 10,
                "keywords": ["mlflow", "dvc", "wandb", "kubeflow", "model registry", "experiment tracking", "data drift", "mlops"],
            },
            "Python / Modern Language Core": {
                "weight": 15,
                "category": "Software Engineering",
                "effort_hours": 10,
                "keywords": ["python", "object-oriented programming", "vectorization", "multiprocessing", "profiling", "memory management"],
            },
            "Containerization (Docker)": {
                "weight": 15,
                "category": "Infrastructure",
                "effort_hours": 8,
                "keywords": ["docker", "dockerfile", "docker-compose", "container", "containers", "containerization"],
            },
            "Feature Engineering & Data Pipelines": {
                "weight": 10,
                "category": "Data Systems",
                "effort_hours": 8,
                "keywords": ["feature store", "feature engineering", "pandas", "pyspark", "etl pipeline", "data pipeline"],
            },
            "Fine-Tuning & LLM / Foundation Models": {
                "weight": 10,
                "category": "State-of-the-Art",
                "effort_hours": 12,
                "keywords": ["llm", "large language models", "transformers", "hugging face", "lora", "qlora", "fine-tuning", "rag", "embeddings"],
            },
        },
    },
    "backend_developer": {
        "id": "backend_developer",
        "title": "Backend Systems Engineer",
        "icon": "server",
        "description": "Architects server-side logic, data persistence models, authorization systems, and distributed communication layers.",
        "skills": {
            "REST API & Web Services": {
                "weight": 20,
                "category": "Application Layer",
                "effort_hours": 8,
                "keywords": ["fastapi", "express", "spring boot", "django", "gin", "rest api", "restful api", "restful", "rest apis", "graphql", "crud endpoints"],
            },
            "Database Systems & SQL": {
                "weight": 20,
                "category": "Data Layer",
                "effort_hours": 8,
                "keywords": ["postgresql", "postgres", "mysql", "sqlalchemy", "prisma", "hibernate", "indexing", "transactions", "acid", "query optimization", "sql"],
            },
            "Authentication, Security & Authorization": {
                "weight": 15,
                "category": "Security",
                "effort_hours": 8,
                "keywords": ["jwt", "oauth2", "oauth", "bcrypt", "rbac", "session management", "https", "owasp", "cors", "csrf"],
            },
            "System Design, Scalability & Caching": {
                "weight": 15,
                "category": "Architecture",
                "effort_hours": 10,
                "keywords": ["redis", "memcached", "caching", "load balancer", "horizontal scaling", "rate limiting", "system design", "sharding"],
            },
            "Asynchronous Tasks & Event Streaming": {
                "weight": 15,
                "category": "Messaging",
                "effort_hours": 10,
                "keywords": ["celery", "rabbitmq", "kafka", "redis pub/sub", "asyncio", "background workers", "message queues", "webhooks"],
            },
            "Containerization (Docker)": {
                "weight": 15,
                "category": "DevOps Integration",
                "effort_hours": 8,
                "keywords": ["docker", "dockerfile", "docker-compose", "container", "containers", "containerization"],
            },
        },
    },
    "devops_engineer": {
        "id": "devops_engineer",
        "title": "DevOps & Cloud Engineer",
        "icon": "cloud",
        "description": "Automates deployment pipelines, ensures cloud infrastructure reliability, and builds resilient container platforms.",
        "skills": {
            "Containerization (Docker)": {
                "weight": 25,
                "category": "Containers",
                "effort_hours": 8,
                "keywords": ["docker", "dockerfile", "docker-compose", "container", "containers", "containerization", "kubernetes", "k8s", "helm"],
            },
            "CI/CD Automation Pipelines": {
                "weight": 20,
                "category": "Automation",
                "effort_hours": 8,
                "keywords": ["ci/cd", "continuous integration", "github actions", "gitlab ci", "jenkins", "argocd", "pipeline as code", "automated deployment"],
            },
            "Infrastructure as Code (IaC)": {
                "weight": 15,
                "category": "IaC",
                "effort_hours": 10,
                "keywords": ["terraform", "cloudformation", "ansible", "pulumi", "infrastructure as code", "iac"],
            },
            "Linux Systems & Shell Scripting": {
                "weight": 15,
                "category": "Operating Systems",
                "effort_hours": 6,
                "keywords": ["linux", "bash", "shell scripting", "shell scripts", "systemd", "cron", "ssh"],
            },
            "Cloud Platforms (AWS / GCP / Azure)": {
                "weight": 15,
                "category": "Cloud Infrastructure",
                "effort_hours": 10,
                "keywords": ["aws", "amazon web services", "gcp", "google cloud", "azure", "ec2", "s3", "iam", "vpc"],
            },
            "Monitoring, Logging & Observability": {
                "weight": 10,
                "category": "Observability",
                "effort_hours": 6,
                "keywords": ["prometheus", "grafana", "elk stack", "opentelemetry", "datadog", "cloudwatch", "observability", "metrics collection"],
            },
        },
    },
    "data_engineer": {
        "id": "data_engineer",
        "title": "Data Engineer",
        "icon": "database",
        "description": "Constructs reliable data pipelines, data warehouses, and distributed processing infrastructure for batch and real-time data.",
        "skills": {
            "Database Systems & SQL": {
                "weight": 20,
                "category": "Data Architecture",
                "effort_hours": 8,
                "keywords": ["advanced sql", "window functions", "star schema", "dimensional modeling", "partitioning", "indexing", "postgresql", "sql"],
            },
            "Distributed Computing (Spark / PySpark)": {
                "weight": 20,
                "category": "Big Data Processing",
                "effort_hours": 12,
                "keywords": ["apache spark", "pyspark", "spark sql", "spark streaming", "distributed computing", "hadoop", "databricks"],
            },
            "Data Pipeline Orchestration (Airflow)": {
                "weight": 15,
                "category": "Orchestration",
                "effort_hours": 8,
                "keywords": ["apache airflow", "airflow", "dag", "dagster", "prefect", "etl pipeline", "data pipeline orchestration"],
            },
            "Python / Modern Language Core": {
                "weight": 15,
                "category": "Programming",
                "effort_hours": 10,
                "keywords": ["python", "scala", "pandas", "polars", "pyarrow", "data structures", "concurrency"],
            },
            "Data Warehousing & Lakehouse (Snowflake / BigQuery)": {
                "weight": 15,
                "category": "Storage & Analytics",
                "effort_hours": 10,
                "keywords": ["snowflake", "bigquery", "redshift", "dbt", "delta lake", "iceberg", "data warehouse", "lakehouse"],
            },
            "Streaming & Message Brokers (Kafka)": {
                "weight": 15,
                "category": "Real-Time Systems",
                "effort_hours": 10,
                "keywords": ["apache kafka", "kafka", "flink", "spark streaming", "event streaming", "rabbitmq", "message queues"],
            },
        },
    },
}

# Implicit skill inference map: if candidate possesses a specific key framework/tool,
# they implicitly exhibit underlying competencies with given confidence score.
IMPLICIT_SKILL_INFERENCE: List[Dict[str, Any]] = [
    {
        "trigger_keywords": ["pytorch", "tensorflow", "keras"],
        "implied_skill": "Python / Modern Language Core",
        "confidence": 0.95,
        "rationale": "High-level deep learning frameworks require strong fluency in Python and object-oriented concepts.",
    },
    {
        "trigger_keywords": ["fastapi", "flask", "django"],
        "implied_skill": "Python / Modern Language Core",
        "confidence": 0.95,
        "rationale": "Python web frameworks directly demonstrate core Python fluency.",
    },
    {
        "trigger_keywords": ["fastapi", "flask", "django", "express", "spring boot"],
        "implied_skill": "REST API & Web Services",
        "confidence": 0.92,
        "rationale": "Developing applications in modern backend frameworks naturally builds and validates REST API competence.",
    },
    {
        "trigger_keywords": ["kubernetes", "k8s", "helm"],
        "implied_skill": "Containerization (Docker)",
        "confidence": 0.98,
        "rationale": "Kubernetes orchestration fundamentally operates on containerized workloads and Docker image specs.",
    },
    {
        "trigger_keywords": ["pyspark", "apache spark"],
        "implied_skill": "Python for Data Science (Pandas, NumPy)",
        "confidence": 0.90,
        "rationale": "Spark DataFrame operations and PySpark workflows mirror and build upon Pandas API fundamentals.",
    },
    {
        "trigger_keywords": ["scikit-learn", "sklearn", "xgboost"],
        "implied_skill": "Python for Data Science (Pandas, NumPy)",
        "confidence": 0.92,
        "rationale": "Training Scikit-Learn or XGBoost models relies on Pandas DataFrame preprocessing and NumPy arrays.",
    },
    {
        "trigger_keywords": ["github actions", "gitlab ci", "jenkins"],
        "implied_skill": "Version Control & Git Collaboration",
        "confidence": 0.95,
        "rationale": "Automated CI/CD pipelines operate directly on Git branches, pull requests, and commit hooks.",
    },
    {
        "trigger_keywords": ["sqlalchemy", "prisma", "hibernate", "django orm"],
        "implied_skill": "Database Systems & SQL",
        "confidence": 0.90,
        "rationale": "ORM schema management and query tuning require relational database modeling and SQL understanding.",
    },
]

# Curated multi-tier learning roadmap with exact documentation links and portfolio mini-project prompts.
CURATED_LEARNING_RESOURCES: Dict[str, Dict[str, Any]] = {
    "Containerization (Docker)": {
        "effort_hours": 8,
        "resources": [
            {
                "title": "Docker Getting Started Guide (Official)",
                "url": "https://docs.docker.com/get-started/",
                "type": "Documentation",
                "estimated_hours": 4,
            },
            {
                "title": "Docker & Containers for Beginners (freeCodeCamp)",
                "url": "https://www.freecodecamp.org/news/what-is-docker-used-for-a-docker-container-tutorial-for-beginners/",
                "type": "Interactive Tutorial",
                "estimated_hours": 4,
            },
        ],
        "mini_project": {
            "title": "Multi-Service Containerized Web App",
            "description": "Containerize a REST API (FastAPI/Node) and a PostgreSQL database using Docker Compose, configuring environment variables, persistent volumes, and healthchecks.",
            "proof_benefit": "Gives you a verifiable Dockerfile and docker-compose.yml to showcase directly on GitHub.",
        },
    },
    "Database Systems & SQL": {
        "effort_hours": 8,
        "resources": [
            {
                "title": "PostgreSQL Tutorial for Beginners",
                "url": "https://www.postgresqltutorial.com/",
                "type": "Comprehensive Guide",
                "estimated_hours": 5,
            },
            {
                "title": "SQLBolt - Interactive SQL Lessons",
                "url": "https://sqlbolt.com/",
                "type": "Interactive Practice",
                "estimated_hours": 3,
            },
        ],
        "mini_project": {
            "title": "Normalized E-Commerce Analytics Schema",
            "description": "Design a 3NF relational database schema for order processing with indexes, foreign keys, and complex analytical SQL queries utilizing Window Functions and CTEs.",
            "proof_benefit": "Demonstrates relational data modeling and advanced SQL querying beyond basic CRUD.",
        },
    },
    "REST API & Web Services": {
        "effort_hours": 8,
        "resources": [
            {
                "title": "FastAPI Official Interactive Tutorial",
                "url": "https://fastapi.tiangolo.com/tutorial/",
                "type": "Documentation & Hands-on",
                "estimated_hours": 5,
            },
            {
                "title": "Designing RESTful APIs (HTTP Standards)",
                "url": "https://restfulapi.net/",
                "type": "Standard Architecture",
                "estimated_hours": 3,
            },
        ],
        "mini_project": {
            "title": "Secure CRUD REST API with Authentication",
            "description": "Build a REST API featuring JWT authentication, request validation, pagination, and automated OpenAPI documentation.",
            "proof_benefit": "Provides production-grade API implementation evidence on your resume.",
        },
    },
    "Automated Testing & CI/CD Basics": {
        "effort_hours": 6,
        "resources": [
            {
                "title": "Effective Python Testing With Pytest",
                "url": "https://realpython.com/pytest-python-testing/",
                "type": "Tutorial",
                "estimated_hours": 3,
            },
            {
                "title": "GitHub Actions Quickstart Guide",
                "url": "https://docs.github.com/en/actions/quickstart",
                "type": "Official Documentation",
                "estimated_hours": 3,
            },
        ],
        "mini_project": {
            "title": "Automated Testing Workflow with GitHub Actions",
            "description": "Create a GitHub repository with unit and integration tests configured to run automatically on every pull request using GitHub Actions with code coverage badges.",
            "proof_benefit": "Shows recruiters you write production-ready, test-tested software.",
        },
    },
    "Machine Learning Algorithms (Scikit-Learn)": {
        "effort_hours": 12,
        "resources": [
            {
                "title": "Scikit-Learn User Guide & Model Selection",
                "url": "https://scikit-learn.org/stable/user_guide.html",
                "type": "Official Documentation",
                "estimated_hours": 7,
            },
            {
                "title": "Kaggle Machine Learning Foundations",
                "url": "https://www.kaggle.com/learn/intro-to-machine-learning",
                "type": "Hands-on Practice",
                "estimated_hours": 5,
            },
        ],
        "mini_project": {
            "title": "End-to-End Customer Churn Predictor",
            "description": "Train, evaluate, and compare Logistic Regression, Random Forest, and XGBoost models on a public dataset, applying cross-validation and hyperparameter tuning.",
            "proof_benefit": "Demonstrates systematic model evaluation, metric selection, and clean Scikit-Learn pipelines.",
        },
    },
    "Deep Learning Frameworks (PyTorch/TensorFlow)": {
        "effort_hours": 14,
        "resources": [
            {
                "title": "PyTorch 60-Minute Blitz",
                "url": "https://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html",
                "type": "Official Tutorial",
                "estimated_hours": 4,
            },
            {
                "title": "Deep Learning with PyTorch (Full Course)",
                "url": "https://github.com/mrdbourke/pytorch-deep-learning",
                "type": "Interactive Notebooks",
                "estimated_hours": 10,
            },
        ],
        "mini_project": {
            "title": "Custom Neural Classifier with PyTorch Lightning",
            "description": "Implement a custom neural network or fine-tune a pre-trained Vision/NLP model, tracking loss curves and saving optimal checkpoint weights.",
            "proof_benefit": "Validates tensor manipulation, backpropagation knowledge, and model training competency.",
        },
    },
    "Model Deployment & Production Serving": {
        "effort_hours": 10,
        "resources": [
            {
                "title": "Deploying Machine Learning Models with FastAPI",
                "url": "https://fastapi.tiangolo.com/advanced/custom-response/",
                "type": "Tutorial",
                "estimated_hours": 5,
            },
            {
                "title": "ONNX Runtime High-Performance Inference",
                "url": "https://onnxruntime.ai/docs/",
                "type": "Official Guide",
                "estimated_hours": 5,
            },
        ],
        "mini_project": {
            "title": "Microservice ML Inference Server",
            "description": "Export a trained Scikit-Learn or PyTorch model to ONNX format, bundle it inside a lightweight FastAPI container, and benchmark p95 inference latency.",
            "proof_benefit": "Proves you understand production deployment and inference latency constraints.",
        },
    },
    "CI/CD Automation Pipelines": {
        "effort_hours": 8,
        "resources": [
            {
                "title": "GitHub Actions Guide for CI/CD",
                "url": "https://docs.github.com/en/actions",
                "type": "Documentation",
                "estimated_hours": 4,
            },
            {
                "title": "GitLab CI/CD Pipeline Architecture",
                "url": "https://docs.gitlab.com/ee/ci/",
                "type": "Reference",
                "estimated_hours": 4,
            },
        ],
        "mini_project": {
            "title": "Continuous Deployment Pipeline to Cloud/Registry",
            "description": "Build a pipeline that lints code, runs unit tests, builds a Docker image on green, and pushes the tagged image to GitHub Container Registry.",
            "proof_benefit": "Demonstrates industry-standard automation and pipeline reliability.",
        },
    },
    "Distributed Computing (Spark / PySpark)": {
        "effort_hours": 12,
        "resources": [
            {
                "title": "PySpark Official Quickstart & DataFrames",
                "url": "https://spark.apache.org/docs/latest/api/python/getting_started/index.html",
                "type": "Official Guide",
                "estimated_hours": 6,
            },
            {
                "title": "Distributed Data Processing with Apache Spark",
                "url": "https://databricks.com/spark/getting-started-with-apache-spark",
                "type": "Tutorial",
                "estimated_hours": 6,
            },
        ],
        "mini_project": {
            "title": "Multi-Gigabyte Batch Processing Pipeline with PySpark",
            "description": "Process a large public dataset using PySpark, performing transformations, window aggregations, and saving partitioned Parquet files.",
            "proof_benefit": "Proves ability to process big data at scale beyond single-node Pandas limits.",
        },
    },
    "Data Pipeline Orchestration (Airflow)": {
        "effort_hours": 8,
        "resources": [
            {
                "title": "Apache Airflow Quick Start",
                "url": "https://airflow.apache.org/docs/apache-airflow/stable/start.html",
                "type": "Official Documentation",
                "estimated_hours": 4,
            },
            {
                "title": "ETL Pipelines with Airflow & Python",
                "url": "https://www.astronomer.io/guides/",
                "type": "Best Practices Guide",
                "estimated_hours": 4,
            },
        ],
        "mini_project": {
            "title": "Automated Daily API Ingestion DAG",
            "description": "Create an Airflow DAG with custom operators/sensors to fetch data daily from a public REST API, clean it, and load it into PostgreSQL with retry and alert handling.",
            "proof_benefit": "Direct evidence of production data engineering orchestration.",
        },
    },
    "System Design, Scalability & Caching": {
        "effort_hours": 10,
        "resources": [
            {
                "title": "System Design Primer by Donne Martin",
                "url": "https://github.com/donnemartin/system-design-primer",
                "type": "Comprehensive Open Source",
                "estimated_hours": 6,
            },
            {
                "title": "Redis University - Fast In-Memory Caching",
                "url": "https://university.redis.com/",
                "type": "Course",
                "estimated_hours": 4,
            },
        ],
        "mini_project": {
            "title": "High-Throughput Rate-Limited API with Redis Caching",
            "description": "Implement a distributed rate-limiter and cache-aside query pattern with Redis in front of a relational database.",
            "proof_benefit": "Validates system scalability, latency awareness, and in-memory caching skills.",
        },
    },
}

# Fallback generic resource generator for any other technical skill
def get_resource_for_skill(skill_name: str) -> Dict[str, Any]:
    if skill_name in CURATED_LEARNING_RESOURCES:
        return CURATED_LEARNING_RESOURCES[skill_name]
    
    clean_query = skill_name.replace("/", " ").replace("&", " ")
    return {
        "effort_hours": 8,
        "resources": [
            {
                "title": f"Mastering {skill_name} - Hands-On Guide",
                "url": f"https://devdocs.io/#q={clean_query.replace(' ', '+')}",
                "type": "Reference & Documentation",
                "estimated_hours": 4,
            },
            {
                "title": f"Practical {skill_name} Tutorial & Exercises",
                "url": "https://roadmap.sh",
                "type": "Community Roadmap & Practice",
                "estimated_hours": 4,
            },
        ],
        "mini_project": {
            "title": f"{skill_name} Demonstration Project",
            "description": f"Build an isolated project implementing key capabilities of {skill_name}, documenting architecture, tests, and setup instructions in a GitHub README.",
            "proof_benefit": f"Creates demonstrable proof of {skill_name} proficiency on your technical portfolio.",
        },
    }
