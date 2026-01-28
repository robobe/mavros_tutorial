```
./bin/arducopter --model copter --defaults params/basic.parm  -I0
```

```
ros2 run mavros mavros_node --ros-args   -p fcu_url:=tcp://127.0.0.1:5760   -p gcs_url:=udp://@14550
```

```
ros2 service call /mavros/param/get_parameters rcl_interfaces/srv/GetParameters \
"{names: ['ARMING_CHECK']}"
```

```
ros2 service call /mavros/param/set mavros_msgs/srv/ParamSetV2 "{param_id: 'ARMING_CHECK', value: {type: 2, integer_value: 1}}"

```