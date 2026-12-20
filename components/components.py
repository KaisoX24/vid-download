from pathlib import Path
from questionary import form,select,confirm,path,text,ValidationError,Validator
from urllib.parse import urlparse

from styles.styles import custom_style,confirm_style

class _ValidateUrl(Validator):
    def validate(self,document:str):
        url=document.text
        if not url:
            raise ValidationError(
                message="Please Enter a Valid Url!!"
            )
        
        result = urlparse(url.strip())

        if not all([result.scheme in ['http', 'https'], result.netloc]):
            raise ValidationError(
                message="Please Enter a Valid Url!!"
            )

class _ValidateInt(Validator):
    def validate(self,document):
        value=document.text.strip()
        if not value.isdecimal() or int(value)<1:
            raise ValidationError(
                message="Please enter a whole number greater than 0.",
                cursor_position=len(document.text),
            )


def url_component(message:str)->str|None:
    url=text(
        message=message,
        validate=_ValidateUrl,
        style=custom_style
    )
    url=url.ask()
    return url

def num_component(message:str)->str|None:
    num=text(
        message=message,
        validate=_ValidateInt,
        style=custom_style
    )
    num=num.ask()
    return num

def trim_component_want(message:str)->bool:
    wants=confirm(
        message=message,
        default=False,
        style=confirm_style
    )
    wants=wants.ask()
    return wants

def selection_form(message:str,options:list[str],default):
    selection_form = form(
        first=select(
            message=message,
            choices=options,
            instruction="↑/↓ Navigate · Enter Confirm",
            style=custom_style,
            use_indicator=True,
            default=default
        ),
        second=confirm(
            "Would you like to continue with this option? (y/n):",
            style=confirm_style,
            default=True,
            auto_enter=False,
            qmark="?",
            instruction="←/→ Select · Enter Confirm "
    ))
    opt=selection_form.ask()
    return opt

def select_path(message: str, default: str = "downloads") -> Path | None:
    selected_path = path(
        message=message,
        default=default,
        only_directories=True,
        style=custom_style,
        qmark="📁",
    ).ask()

    if not selected_path:
        return None

    return Path(selected_path).expanduser()
