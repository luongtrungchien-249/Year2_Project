import re
import sympy
from typing import Type
from pydantic import BaseModel, Field
from app.domain.interfaces import ITool

class MathInputSchema(BaseModel):
    expression: str = Field(
        ...,
        description="The mathematical expression to evaluate, e.g. '(15 * 8) + 40' or 'sqrt(144) * 2'"
    )

class CalculateTool(ITool):
    """
    Adapter Tool: Evaluates mathematical expressions deterministically.
    """
    @property
    def name(self) -> str:
        return "calculate"

    @property
    def description(self) -> str:
        return "Evaluates mathematical expressions safely using algebraic engine. Pass expression as string."

    @property
    def args_schema(self) -> Type[BaseModel]:
        return MathInputSchema

    async def execute(self, expression: str, **kwargs) -> str:
        try:
            # Filter unsafe characters
            clean_expr = re.sub(r'[^0-9+\-*/().\s^%a-zA-Z]', '', expression).strip()
            if not clean_expr:
                return "Error: Empty or invalid mathematical expression provided."

            # Evaluate with SymPy
            result = sympy.sympify(clean_expr)
            # Evaluate numeric approximation if applicable
            numeric_val = result.evalf() if hasattr(result, "evalf") else result
            return str(numeric_val)
        except Exception as e:
            return f"Math Evaluation Error: {str(e)}"
