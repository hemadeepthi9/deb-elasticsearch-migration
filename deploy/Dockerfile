FROM public.ecr.aws/careers360/cnext-backend-base:arm64

ENV PYTHONUNBUFFERED 1

USER root

RUN  apt-get update -y && \
     apt-get install -y gcc-x86-64-linux-gnu g++ libc6-dev unixodbc-dev linux-headers-generic make openssh-client  && \
     apt-get install -y default-libmysqlclient-dev
# Configure project
WORKDIR /home/ubuntu/main/cnext-backend-deb
COPY requirements.txt /home/ubuntu/main/cnext-backend-deb/requirements.txt
RUN pip3 install -r requirements.txt

#test

COPY . /home/ubuntu/main/cnext-backend-deb
EXPOSE 8080
ENTRYPOINT bash ./deploy/run.bash
