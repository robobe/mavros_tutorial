FROM jazzy_dev:latest

RUN apt-get update \
  && apt-get install -y -qq --no-install-recommends \
    ros-jazzy-mavros \
    ros-jazzy-mavros-extras \
    ros-jazzy-mavros-msgs \
   && rm -rf /var/lib/apt/lists/*

RUN wget https://raw.githubusercontent.com/mavlink/mavros/ros2/mavros/scripts/install_geographiclib_datasets.sh -O  /tmp/install_geographiclib_datasets.sh
RUN chmod +x /tmp/install_geographiclib_datasets.sh && /tmp/install_geographiclib_datasets.sh