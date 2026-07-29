import src.v1.config       # ← this line *must* be first
import os



from fastapi import Depends, FastAPI
from t.auth import verify_token
from t.metrics import setup_metrics
from t.swagger import swagger_initialize

from src.v1.resources.certificate.router import router as certificate_router
from src.v1.resources.computers.router import router as computers_router
from src.v1.resources.dhcp.router import router as dhcp_router
from src.v1.resources.dns.router import router as dns_router
from src.v1.resources.gmsa.router import router as gmsa_router
from src.v1.resources.organizational_units.router import router as ou_router
from src.v1.resources.svc_users.router import router as svc
from src.v1.resources.users.router import router as users_router

# Get root url path
root_path = os.getenv("FASTAPI_ROOT_PATH", "")
openapi_url = f"{root_path}/openapi.json"
# Get root url path
root_path = os.getenv("FASTAPI_ROOT_PATH", "")
openapi_url = f"{root_path}/openapi.json"

# Initialize FastAPI app
app = FastAPI(docs_url=None, root_path=root_path, openapi_url=openapi_url)

# Initialize Swagger UI
swagger_initialize(app, "Domain services' DNS API", root_path)

# app.include_router(ilai_dns_router, prefix="/api/v1/dns-ilai", tags=["DNS - v2"], dependencies=[Depends(verify_token)])
app.include_router(
    dns_router,
    prefix="/api/v1/dns",
    tags=["DNS - v2"],
    dependencies=[Depends(verify_token)],
)
app.include_router(
    computers_router,
    prefix="/api/v1/computers",
    tags=["Computers - v1"],
    dependencies=[Depends(verify_token)],
)
app.include_router(
    certificate_router, prefix="/api/v1/certificate", tags=["Certificate - v1"]
)
app.include_router(
    svc,
    prefix="/api/v1/svc_users",
    tags=["SVC - v1"],
    dependencies=[Depends(verify_token)],
)
app.include_router(
    users_router,
    prefix="/api/v1/users",
    tags=["Users - v1"],
    dependencies=[Depends(verify_token)],
)
app.include_router(
    ou_router,
    prefix="/api/v1/ou",
    tags=["OU - v1"],
    dependencies=[Depends(verify_token)],
)

app.include_router(dhcp_router, prefix="/api/v1/dhcp", tags=["Dhcp - v1"])
app.include_router(gmsa_router, prefix="/api/v1/gmsa", tags=["GMSA - v1"], dependencies=[Depends(verify_token)])

# Setup metrics
setup_metrics(app, "Domain services' DNS API")


@app.get("/healthcheck")
def health_check():
    return {"status": "healthy"}
