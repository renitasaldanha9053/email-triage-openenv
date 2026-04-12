FROM python:3.10

# Create non-root user (HF best practice)
RUN useradd -m -u 1000 user
USER user

# Set working directory
WORKDIR /app

# Ensure local bin is in PATH
ENV PATH="/home/user/.local/bin:$PATH"

# Copy only requirements first (better caching)
COPY --chown=user requirements.txt requirements.txt

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Now copy full project (INCLUDING pyproject.toml)
COPY --chown=user . /app

# Expose port (optional but good practice)
EXPOSE 7860

# Start via python entrypoint (IMPORTANT for validator)
CMD ["python", "-m", "server.app"]