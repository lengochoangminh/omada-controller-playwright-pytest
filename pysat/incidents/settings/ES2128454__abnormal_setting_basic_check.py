# import sys, os
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

import sys, subprocess, logging
from pysat.sat_test import TestCase, CaseInfo
from pysat.sat_result import ResultInfo
from pysat import sat_conf
from pathlib import Path


logger = logging.getLogger(__name__)
current_file = Path(__file__)
test_case_name = current_file.stem
test_case_id = test_case_name.split("__")[0].split("_")[-1]


class Test(TestCase):
    def __init__(self):
        TestCase.__init__(self)
        self.logger = logging.getLogger(self.__class__.__name__)

        self.case_info = CaseInfo()
        self.case_info.name = test_case_name
        self.case_info.id = test_case_id
        # self.case_info.version = "20251111"
        # self.case_info.author = "minh.le@tp-link.com"
        # self.case_info.runtime = "3min"
        self.case_info.testbeds = self.get_testbed_list()
        # self.case_info.description = """        
        # TBD
        # """

    def add_task(self):
        self.register_case(self.pysat_test_case, self.case_info)

    def pysat_test_case(self):
        try:
            _gcfg = sat_conf.TestbedConfig()
                        
            _headed_mode = _gcfg.get("headed_mode")            
            _login_username = _gcfg.get("username")
            _login_password = _gcfg.get("password")                        

            pysat_result = ResultInfo()
            self.logger.info(f"Start sub-process with Pytest code: ")
            test_path = f"D:/Omada-Controller-Web-Auto/pytests/"                        
            
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",                    
                    test_path,
                    "-sv",    
                    "--testlink-id",
                    test_case_id,
                    "--trace-mode=on",                                        
                    "--headed" if _headed_mode == "true" else "",
                    f"--login_username={_login_username}",
                    f"--login_password={_login_password}",
                    
                ],
                capture_output=True,
                text=True,
                check=False,
                cwd="D:/US_BVT_Software_WebAutomation/cases/test/debug/Omada-Controller-Web-Auto",
            )
            # self.logger.info(f"Sub-Process errors/warnings : {result.stderr}")
            # self.logger.info(f"Sub-Process stdout : {result.stdout}")

            if result.returncode == 0:
                pysat_result.add_result(
                    passfail=ResultInfo.PASS, test_comment=f"Test ran successfully"
                )
            else:
                error_msg = f"{result.stdout}\n"  # PyTest Output
                self.logger.error(error_msg)
                pysat_result.add_result(
                    passfail=ResultInfo.FAIL, test_comment=error_msg
                )
                self.break_test(error_msg)                        

            return pysat_result
        except Exception as e:
            pysat_result = ResultInfo()

            error_msg = f"Test failed with exception: {e}"
            self.logger.error(error_msg)
            pysat_result.add_result(passfail=ResultInfo.FAIL, test_comment=error_msg)
            self.break_test(error_msg)
        return pysat_result
