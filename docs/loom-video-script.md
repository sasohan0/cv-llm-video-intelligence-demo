# 2-Minute Self-Presentation Video Script

Hi, I’m Solih Ahmad Sohan from Bangladesh. I work across AI-assisted development, automation, and developer enablement, and I’m applying for the AI Engineer role because the stack matches the direction I’m actively building toward: Python backend, computer vision, LLM workflows, and production-style systems.

For Python backend, my strongest relevant project is this CV + LLM Video Intelligence API. It uses FastAPI for the REST and WebSocket layer, accepts image or video uploads, creates a job record, then processes the task asynchronously using Celery and Redis in the full Docker setup. I designed it this way because video inference should not block the request-response cycle.

For computer vision, the project uses YOLO through Ultralytics, OpenCV for annotated output generation, and an FFmpeg-ready Docker image for video processing. The pipeline supports image and video files, frame-stride sampling, confidence threshold configuration, detection JSON, and annotated output URLs. Even though this is a compact demo, the structure mirrors a real product workflow: upload, queue, process, report, and review.

For LLM and generative AI work, I added a structured report layer. If an OpenAI key is available, the app can produce a JSON-schema-style report from the detections. If not, it falls back to a local heuristic report so the system remains runnable without credentials.

A hard production issue I’ve dealt with in similar AI workflows is reliability around long-running tasks: partial outputs, slow processing, unclear status, and debugging across multiple steps. My approach is to isolate stages, log progress, expose job status, and make each output inspectable.

I’m available for 40 hours per week remotely. Based on the posted range, I’m comfortable starting around 700 to 900 USD per month, with growth tied to product milestones and contribution.
