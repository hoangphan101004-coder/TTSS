"""Stable domain errors shared by host code and the future GPU runtime."""


class ProjectError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class InputError(ProjectError, ValueError):
    pass


class OpenCLError(ProjectError):
    def __init__(self, code: str, message: str, *, api=None, opencl_code=None,
                 build_log=None):
        super().__init__(code, message)
        self.api = api
        self.opencl_code = opencl_code
        self.build_log = build_log
        self.cleanup_errors = []

    def to_dict(self):
        return {key: getattr(self, key) for key in
                ('code', 'api', 'opencl_code', 'build_log', 'cleanup_errors')} | {'message': str(self)}
