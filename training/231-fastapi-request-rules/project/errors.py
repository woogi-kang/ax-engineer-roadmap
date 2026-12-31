from fastapi import HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

OURS = {
    400: ("BAD_REQUEST", "요청을 확인해 주세요"),
    401: ("LOGIN_REQUIRED", "로그인해 주세요"),
    404: ("NO_ADDRESS", "없는 주소예요"),
    405: ("NO_METHOD", "이 주소에서는 할 수 없는 요청이에요"),
}
MESSAGES = {
    "missing": "꼭 적어야 해요",
    "int_parsing": "숫자로 적어 주세요",
    "greater_than": "{gt}보다 큰 수를 적어 주세요",
    "greater_than_equal": "{ge} 이상으로 적어 주세요",
    "less_than_equal": "{le} 이하로 적어 주세요",
    "string_too_short": "{min_length}자 이상 적어 주세요",
    "extra_forbidden": "모르는 이름이에요",
    "timezone_aware": "시간대까지 적어 주세요. 예: +09:00",
    "value_error": "{error}",
}


class Field(BaseModel):
    name: str
    message: str


class ErrorBody(BaseModel):
    code: str
    detail: str
    requestId: str
    fields: list[Field] | None = None


class ShopError(HTTPException):
    def __init__(self, status_code, code, detail, headers=None):
        super().__init__(status_code, detail, headers)
        self.code = code


def answer(request, status_code, code, detail, headers=None, fields=None):
    body = {"code": code, "detail": detail, "requestId": request.state.number}
    if fields is not None:
        body["fields"] = fields
    return JSONResponse(body, status_code=status_code, headers=headers)


def on_http_error(request, error):
    if isinstance(error, ShopError):
        code, detail = error.code, error.detail
    else:
        code, detail = OURS.get(error.status_code, ("ERROR", str(error.detail)))
    return answer(request, error.status_code, code, detail, error.headers)


def on_wrong_input(request, error):
    fields = []
    for problem in error.errors():
        text = MESSAGES.get(problem["type"], "값을 확인해 주세요")
        name = ".".join(str(part) for part in problem["loc"][1:]) or "body"
        fields.append({"name": name, "message": text.format(**problem.get("ctx", {}))})
    return answer(request, 422, "WRONG_INPUT", "입력한 값을 확인해 주세요", fields=fields)


def on_database_down(request, error):
    headers = {"Retry-After": "10"}
    return answer(request, 503, "TRY_LATER", "잠시 뒤에 다시 해 주세요", headers)
