FROM ollama/ollama:0.40.25 AS builder
ENV OLLAMA_MODELS=/models
RUN mkdir -p /models && (ollama serve & sleep 8 && ollama pull qwen2.5:0.5b && sleep 2)

FROM ollama/ollama:0.40.25
ENV OLLAMA_MODELS=/models OLLAMA_HOST=0.0.0.0:11434 HOME=/home/app
RUN useradd -m -u 10001 app
COPY --from=builder --chown=10001:10001 /models /models
USER 10001
EXPOSE 11434
