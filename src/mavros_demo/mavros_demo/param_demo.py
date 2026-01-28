#!/usr/bin/env python3

import rclpy
from typing import cast
from rclpy.node import Node
from rclpy.task import Future
from mavros_msgs.srv import ParamSetV2

class ParamSetter(Node):
    def __init__(self):
        super().__init__('param_setter')

        self.cli = self.create_client(ParamSetV2, '/mavros/param/set')
        self.cli.wait_for_service()
        self._timeout_timer = None

    def set_arming_check(self):
        req = ParamSetV2.Request()
        req.param_id = 'ARMING_CHECK'
        req.value.type = 2               # integer
        req.value.integer_value = 0

        future = self.cli.call_async(req)
        future.add_done_callback(self.on_set_done)
        self._timeout_timer = self.create_timer(
            5.0,
            lambda: self._on_call_timeout(future),
        )

    def on_set_done(self, future: Future) -> None:
        try:
            res = future.result()
            res = cast(ParamSetV2.Response, res)
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')
            self._cancel_timeout_timer()
            return

        self._cancel_timeout_timer()
        if res.success:
            self.get_logger().info(
                f'Param set OK: {res.value.integer_value}'
            )
        else:
            self.get_logger().warn(
                f'Param set FAILED'
            )

    def _on_call_timeout(self, future: Future) -> None:
        if future.done():
            self._cancel_timeout_timer()
            return
        self.get_logger().error('Service call timed out')
        future.cancel()
        self._cancel_timeout_timer()

    def _cancel_timeout_timer(self) -> None:
        if self._timeout_timer is not None:
            self._timeout_timer.cancel()
            self._timeout_timer = None

class ParamSetterBlocking(Node):
    def __init__(self):
        super().__init__('param_setter_blocking')

        self.cli = self.create_client(ParamSetV2, '/mavros/param/set')
        self.cli.wait_for_service()

    def set_arming_check(self, timeout_sec: float = 5.0) -> bool:
        req = ParamSetV2.Request()
        req.param_id = 'ARMING_CHECK'
        req.value.type = 2              # PARAMETER_INTEGER
        req.value.integer_value = 0

        future = self.cli.call_async(req)
        self.get_logger().info(f"Setting ARMING_CHECK=0 ...")

        # IMPORTANT: this always returns None
        rclpy.spin_until_future_complete(self, future, timeout_sec=timeout_sec)
        if not future.done():
            self.get_logger().error("Service call timed out")
            future.cancel()
            return False

        if future.cancelled():
            self.get_logger().error("Service future was cancelled")
            return False

        try:
            res = cast(ParamSetV2.Response, future.result())
        except Exception as exc:
            self.get_logger().error(f"Service call failed: {exc}")
            return False

        if res.success:
            self.get_logger().info(f"Param ARMING_CHECK set OK {res.value.integer_value}")
            return True
        else:
            self.get_logger().warn(f"Param ARMING_CHECK set FAILED")
            return False

def main():
    rclpy.init()
    node = ParamSetterBlocking()

    node.set_arming_check()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()


# https://github.com/mavlink/mavros/blob/ros2/mavros/src/plugins/param.cpp#L885
