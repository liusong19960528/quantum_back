from typing import Optional, Dict, Any, List, Tuple
import sys
from authorization.mur.crypt import Crypt
from authorization.mur.user import gen_machine_code, verify_authorization


class LicenseManager:
    """
    一个处理软件授权逻辑的管理器。
    """

    def __init__(self, des_key=b"]6#d)9bG", des_iv=b"H#)c1_r-"):
        """
        初始化 LicenseManager。

        :param des_key: 用于DES加密的8字节密钥。
        :param des_iv: 用于DES加密的8字节初始化向量。
        :raises ValueError: 如果key或iv长度不是8字节。
        """
        if len(des_key) != 8 or len(des_iv) != 8:
            raise ValueError("DES Key 和 IV 长度必须为8字节。")

        self.des_key = des_key
        self.des_iv = des_iv
        self.crypt_instance: Optional[Crypt] = None

        try:
            self.crypt_instance = Crypt(key=self.des_key, iv=self.des_iv)
        except Exception as e:
            print(f"警告: Crypt 实例初始化失败: {e}", file=sys.stderr)

    def get_machine_code(self) -> Optional[str]:
        """
        生成并返回当前机器的机器码。

        :return: 机器码字符串，如果加密实例未初始化或生成失败则返回 None。
        """
        if not self.crypt_instance:
            return None
        try:
            machine_code = gen_machine_code(crypt=self.crypt_instance, to_file=False)
            return machine_code
        except Exception as e:
            print(f"生成机器码时出错: {e}", file=sys.stderr)
            return None

    def activate_license(self, invite_code:str) -> Dict[str, Any]:
        """
        验证提供的用户码（许可证）。

        :param user_code: 管理员提供的用户码。
        :return: 一个包含验证结果的字典:
                 {
                     "success": bool,  # 指示验证操作是否顺利完成（无严重错误）
                     "is_valid": Optional[bool], # 许可证是否有效，如果无法验证则为 None
                     "details": str, # 验证过程的输出或错误信息
                     "message": str    # 操作的总体消息
                 }
        """
        result: Dict[str, Any] = {
            "success": False,
            "is_valid": False,
            "details": str,
            "message": ""
        }

        if not self.crypt_instance:
            result["message"] = "错误: 加密模块未初始化。"
            result["details"].append(result["message"])
            return result
        parts = invite_code.strip().split(':', 1)  # 只分割一次
        user_code = None
        register_code = None
        if len(parts) == 2:
            user_code = parts[0]
            register_code = parts[1]
        else:
            result["message"] = "无效邀请码。"
            return result
        if not user_code:
            result["message"] = "错误: 用户码不能为空。"
            result["details"].append(result["message"])
            return result

        is_valid, verification_details = self._perform_verification(user_code, register_code)
        result["is_valid"] = is_valid
        result["details"] = verification_details
        result["success"] = True
        if is_valid:
            result["message"] = "邀请码验证成功。"
        else:
            result["message"] = "邀请码验证失败或已过期。"

        return result

    def _perform_verification(self, user_code_to_verify: str, register_code_to_verify: str) -> Tuple[bool, str]:
        """内部方法：执行授权验证并捕获输出。"""
        captured_lines: List[str] = []
        is_valid = False
        authorization_output = ""
        try:
            is_valid, authorization_output = verify_authorization(user_code_to_verify, register_code_to_verify,
                                                                  crypt=self.crypt_instance)
        except Exception as e:
            captured_lines.append(f"验证过程中发生异常: {e}")
            is_valid = False
        return is_valid, authorization_output
