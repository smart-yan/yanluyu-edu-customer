import importlib
import inspect
import pkgutil

from atguigu.task.action.base import Action
from atguigu.task.action.builtin.listener import ActionListener
from atguigu.task.action.builtin.response import ActionResponse
from atguigu.task.action.register import ActionRegister
from atguigu.task.action.runner import ActionRunner


def register_builtin_action(action_runner: ActionRunner):
    """
    职责： 将内置的两个action注册到runner中的注册中心
    Args:
        action_runner:

    Returns:

    """
    action_runner.action_register.registry_action(ActionResponse())
    action_runner.action_register.registry_action(ActionListener())


def register_action_package(action_runner: ActionRunner, package_name: str):
    """
    职责：扫描指定包下所有模块，将其中定义的 Action 子类自动注册到注册中心
    Args:
        action_runner:
        package_name: 待扫描的 action 包名

    Returns:

    """
    action_package = importlib.import_module(package_name)

    for _, module_name, is_pkg in pkgutil.iter_modules(path=action_package.__path__,
                                                       prefix=f"{action_package.__name__}."):
        if is_pkg:
            continue
        module = importlib.import_module(module_name)

        for _, class_obj in inspect.getmembers(module, inspect.isclass):

            if not issubclass(class_obj, Action) or class_obj is Action:
                continue

            action_runner.action_register.registry_action(class_obj())


def build_action_runner() -> ActionRunner:
    action_runner = ActionRunner(ActionRegister())

    register_builtin_action(action_runner)
    register_action_package(action_runner, "atguigu.task.action.education")

    return action_runner


if __name__ == '__main__':
    build_action_runner()
