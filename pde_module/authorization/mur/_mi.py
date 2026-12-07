#!/usr/bin/env python
# -*- coding: utf-8 -*-
# -----------------------------------------------

import platform
import re
import subprocess

from psutil import net_if_addrs


class MachineInfo:

    def __init__(self) -> None:
        pass

    def generate(self):
        id = ''
        if self._is_windows():
            id = self._get_windows_id()
        elif self._is_linux():
            id = self._get_linux_id()
        elif self._is_mac():  # 'Darwin' 是 macOS 的内核名
            id = self._get_macos_id()
        else:
            raise RuntimeError(f"Unsupported OS")
        mc = '\n'.join([
            id
        ])
        return mc

    def _get_windows_id(self):
        uuid = self._get_win_disk_uuid()
        return uuid

    def _get_linux_id(self) -> str:
        """(仅Linux) 依次尝试读取 /etc/machine-id 和 /var/lib/dbus/machine-id。"""
        id_paths = ['/etc/machine-id', '/var/lib/dbus/machine-id']
        for path in id_paths:
            try:
                with open(path, 'r') as f:
                    return f.read().strip()
            except FileNotFoundError:
                continue  # 文件不存在，继续尝试下一个
            except IOError as e:
                raise RuntimeError(f"Failed to read machine-id file at {path}.") from e

        # 如果循环结束仍未返回，说明所有路径都尝试失败
        raise RuntimeError(
            "Could not find a machine-id file on Linux (checked /etc/machine-id and /var/lib/dbus/machine-id).")

    def _get_macos_id(self) -> str:
        """(仅macOS) 通过 'system_profiler' 获取硬件UUID。"""
        try:
            output = subprocess.check_output(
                ['system_profiler', 'SPHardwareDataType'],
                text=True,
                stderr=subprocess.DEVNULL
            )
            match = re.search(r'Hardware UUID: ([\w-]+)', output)
            if match:
                return match.group(1)

            # 如果命令成功执行但没有匹配到UUID，这是一个明确的错误
            raise RuntimeError("Hardware UUID not found in system_profiler output.")
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            # 如果命令本身执行失败，也抛出异常
            raise RuntimeError("Failed to execute system_profiler to get macOS UUID.") from e

    def _get_disk_uuid(self):
        uuid = ''
        if self._is_windows():
            uuid = self._get_win_disk_uuid()

        else:
            uuid = self._get_linux_disk_uuid()
        return uuid

    def _get_win_disk_uuid(self):
        '''
        获取硬盘唯一标识。
        tuple = win32api.GetVolumeInformation(path)

            Parameters
                path : string
                        The root path of the volume on which information is being requested.
            Return Value
                The return is a tuple of:
                    string - Volume Name
                    long - Volume serial number.
                    long - Maximum Component Length of a file name.
                    long - Sys Flags - other flags specific to the file system. See the api for details.
                    string - File System Name
        '''
        import win32api
        disk_infos = win32api.GetVolumeInformation("C:\\")
        s_disk_infos = list(map(lambda e: str(e), disk_infos))
        return ';'.join(s_disk_infos[1:])  # 排除最容易修改的分卷名，其他参数除非格盘或重装系统，否则难以改变

    def _get_linux_disk_uuid(self):
        # TODO 因权限问题、或受限于系统组件，尚未有较好方法获取硬盘唯一标识
        return ''

    def _get_net_uuid(self):
        uuid = ''
        if self._is_windows():
            uuid = self._get_win_net_uuid()

        else:
            uuid = self._get_linux_net_uuid()
        return uuid

    def _get_win_net_uuid(self):
        # FIXME win 网卡比较容易改变（例如安装虚拟机等都会新增网卡），暂不纳入标识
        return ''

    def _get_linux_net_uuid(self):
        '''
        获取网卡唯一标识（MAC 地址）
        '''
        macs = []
        for k, v in net_if_addrs().items():
            for item in v:
                address = item[1]
                if len(address) != 17:
                    continue
                if ('-' in address) or (':' in address):
                    macs.append(address)
        return ';'.join(macs)

    def _os(self):
        return platform.system()

    def _is_windows(self):
        return self._os() == 'Windows'

    def _is_mac(self):
        return self._os() == 'Darwin'

    def _is_linux(self):
        return self._os() == 'Linux'
