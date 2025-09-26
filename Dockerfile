FROM python:3.10-slim

#############################
# INSTALL PYTHON DEPENDENCIES
#############################

# install build dependencies for C extensions
RUN apt-get -o Acquire::Max-FutureTime=100000 update \
 && apt-get install -y --no-install-recommends build-essential git \
 && rm -rf /var/lib/apt/lists/*

# create a virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# copy and install python requirements
COPY docker-requirements.txt .
RUN pip install --no-cache-dir -r docker-requirements.txt

# Force replace polars with CPU-compatible version after EMBER2024 installation
RUN pip uninstall -y polars && pip install --no-cache-dir polars-lts-cpu

#############################
# REBASE & DEPLOY CODE
#############################

# rebase to make a smaller image
FROM python:3.10-slim

# install runtime dependencies
RUN apt-get -o Acquire::Max-FutureTime=100000 update \
    && apt-get -y --no-install-recommends install \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# copy python virtual env (all dependencies) from previous image
COPY --from=0 /opt/venv /opt/venv

# add a defender user and group BEFORE copying files
RUN groupadd -r defender && useradd --no-log-init -r -g defender defender

# copy defender code to /opt/defender/defender
COPY defender /opt/defender/defender

# copy models to /opt/defender/models
COPY models /opt/defender/models

# copy main entry point
COPY __main__.py /opt/defender/

# FIX: Change ownership of all copied files to the defender user
RUN chown -R defender:defender /opt/defender

#############################
# SETUP ENVIRONMENT
#############################

# open port 8080
EXPOSE 8080

# switch to defender user
USER defender

# change working directory
WORKDIR /opt/defender/

# update environmental variables
ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/opt/defender"

# Set matplotlib config directory to avoid permission issues
ENV MPLCONFIGDIR=/tmp/matplotlib

# CPU compatibility environment variables for VM/older processors
ENV POLARS_SKIP_CPU_CHECK=1
ENV OPENBLAS_CORETYPE=generic
ENV MKL_NUM_THREADS=1
ENV NUMBA_DISABLE_JIT=1
ENV NUMBA_CPU_NAME=generic

#############################
# RUN CODE
#############################
CMD ["python", "__main__.py"]