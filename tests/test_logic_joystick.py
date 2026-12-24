import unittest
from unittest.mock import Mock, patch

from unitree_sdk2py.utils import joystick


class LogicJoystickTest(unittest.TestCase):
    def test_stick_clicks_do_not_interrupt_other_buttons(self):
        pressed = {0, 9}
        device = Mock()
        device.get_button.side_effect = lambda index: int(index in pressed)
        device.get_axis.return_value = 0.0
        device.get_hat.return_value = (0, 0)
        with patch.object(joystick, "pygame") as pygame:
            pygame.joystick.get_count.return_value = 1
            pygame.joystick.Joystick.return_value = device
            pad = joystick.LogicJoystick()
            pad.update()
            self.assertTrue(pad.LS.on_pressed)
            self.assertFalse(pad.RS.pressed)
            self.assertTrue(pad.A.on_pressed)

            pressed.remove(9)
            pressed.add(10)
            pad.update()
            self.assertTrue(pad.LS.on_released)
            self.assertTrue(pad.RS.on_pressed)
            self.assertTrue(pad.A.pressed)
            self.assertFalse(pad.A.on_pressed)

            pad.update()
            self.assertTrue(pad.RS.pressed)
            self.assertFalse(pad.RS.on_pressed)
            self.assertFalse(pad.LS.on_released)

            pad.LS.click_count = pad.RS.click_count = 2
            pad.reset_all_click_counts()
            self.assertEqual((pad.LS.click_count, pad.RS.click_count), (0, 0))
