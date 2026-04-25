FROM python:3-alpine

# Install Radicale + dependencies
RUN pip install --no-cache-dir radicale passlib bcrypt

# Create user
RUN addgroup -g 1000 radicale && \
    adduser radicale --home /var/lib/radicale --system --uid 1000 --disabled-password -G radicale

# Copy custom auth plugin
COPY radicale_auth_apikey.py /usr/local/lib/python3.14/site-packages/radicale_auth_apikey.py

# Ensure plugin is importable via PYTHONPATH
ENV PYTHONPATH=/usr/local/lib/python3.14/site-packages:$PYTHONPATH

# Persistent storage
VOLUME /var/lib/radicale

USER radicale

EXPOSE 5232

ENTRYPOINT ["python", "-m", "radicale"]
CMD ["--hosts", "0.0.0.0:5232,[::]:5232"]
