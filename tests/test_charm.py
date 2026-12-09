# Copyright 2022 vagrant
# See LICENSE file for licensing details.
#
# Learn more about testing at: https://juju.is/docs/sdk/testing

import unittest
from unittest.mock import Mock
from unittest.mock import patch

from charm import AnsibleCharm
from extensions.ansible_playbook import AnsiblePlaybookError
from ops.testing import Harness


class TestCharm(unittest.TestCase):
    def setUp(self):
        self.harness = Harness(AnsibleCharm)
        self.addCleanup(self.harness.cleanup)
        self.harness.begin()

    def test_config_changed(self):
        self.assertEqual(str(self.harness.charm._stored.crontab), "")
        self.harness.update_config({"crontab": "* * * * * root /usr/bin/true"})
        self.assertEqual(str(self.harness.charm._stored.crontab), "* * * * * root /usr/bin/true")

    @patch("charm.ansible_manager.apply_playbook", return_value=(0, {"localhost": {"ok": 1}}))
    def test_action(self, apply_playbook):
        # the harness doesn't (yet!) help much with actions themselves
        action_event = Mock(params={"tags": ""})
        self.harness.charm._on_ansible_playbook_action(action_event)

        self.assertEqual(apply_playbook.call_args.kwargs["playbook"], "playbook.yaml")
        self.assertEqual(apply_playbook.call_args.kwargs["tags"], "")
        action_event.set_results.assert_called_once_with(
            {"returncode": 0, "results": {"localhost": {"ok": 1}}}
        )
        action_event.fail.assert_not_called()

    @patch("charm.ansible_manager.apply_playbook", side_effect=AnsiblePlaybookError("returned non-zero exit code"))
    def test_action_fail(self, apply_playbook):
        action_event = Mock(params={"tags": "install"})
        self.harness.charm._on_ansible_playbook_action(action_event)

        self.assertEqual(apply_playbook.call_args.kwargs["tags"], "install")
        action_event.fail.assert_called_once_with("Ansible playbook failed: returned non-zero exit code")
        action_event.set_results.assert_not_called()

    # def test_httpbin_pebble_ready(self):
    #     # Simulate making the Pebble socket available
    #     self.harness.set_can_connect("httpbin", True)
    #     # Check the initial Pebble plan is empty
    #     initial_plan = self.harness.get_container_pebble_plan("httpbin")
    #     self.assertEqual(initial_plan.to_yaml(), "{}\n")
    #     # Expected plan after Pebble ready with default config
    #     expected_plan = {
    #         "services": {
    #             "httpbin": {
    #                 "override": "replace",
    #                 "summary": "httpbin",
    #                 "command": "gunicorn -b 0.0.0.0:80 httpbin:app -k gevent",
    #                 "startup": "enabled",
    #                 "environment": {"thing": "🎁"},
    #             }
    #         },
    #     }
    #     # Get the httpbin container from the model
    #     container = self.harness.model.unit.get_container("httpbin")
    #     # Emit the PebbleReadyEvent carrying the httpbin container
    #     self.harness.charm.on.httpbin_pebble_ready.emit(container)
    #     # Get the plan now we've run PebbleReady
    #     updated_plan = self.harness.get_container_pebble_plan("httpbin").to_dict()
    #     # Check we've got the plan we expected
    #     self.assertEqual(expected_plan, updated_plan)
    #     # Check the service was started
    #     service = self.harness.model.unit.get_container("httpbin").get_service("httpbin")
    #     self.assertTrue(service.is_running())
    #     # Ensure we set an ActiveStatus with no message
    #     self.assertEqual(self.harness.model.unit.status, ActiveStatus())
