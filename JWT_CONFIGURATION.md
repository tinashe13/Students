# JWT Configuration Guide

## 🔐 JWT Algorithm Options

The application supports two JWT signing algorithms:

### 1. HS256 (HMAC with SHA-256) ✅ **Recommended for Development**

**Use when:**
- Development environment
- Single application instance
- Simple SECRET_KEY string

**Configuration:**
```env
JWT_ALGORITHM=HS256
SECRET_KEY=your-long-random-secret-key-here
```

**Pros:**
- ✅ Simple setup
- ✅ Works with string SECRET_KEY
- ✅ Fast signing/verification
- ✅ Good for single service

**Cons:**
- ⚠️ Same key for signing and verification
- ⚠️ Secret must be protected

---

### 2. RS256 (RSA with SHA-256) 🔒 **Recommended for Production**

**Use when:**
- Production environment
- Multiple services need to verify tokens
- Integrating with Keycloak/OAuth

**Configuration:**
```env
JWT_ALGORITHM=RS256
# For RS256, SECRET_KEY should be the private RSA key
SECRET_KEY=-----BEGIN RSA PRIVATE KEY-----
MIIEowIBAAKCAQEA...
-----END RSA PRIVATE KEY-----

# Or path to key file:
SECRET_KEY_FILE=/path/to/private_key.pem
```

**Pros:**
- ✅ Asymmetric (public key can verify, only private can sign)
- ✅ More secure for distributed systems
- ✅ Standard for OAuth/OIDC
- ✅ Public key can be shared safely

**Cons:**
- ⚠️ Requires RSA key pair generation
- ⚠️ Slightly slower than HS256

---

## 🛠️ Current Configuration

**Development (Current):**
```yaml
# docker-compose.yml
environment:
  JWT_ALGORITHM: HS256
  SECRET_KEY: 0C6FdcPus2WkBzMi7vV5fp1X9KLNAHnZwQ8DTJjRrEhxYUyG4lbteaogSImq3O
```

---

## 🔄 Switching Between Algorithms

### Switch to HS256 (Simple)

1. Update `docker-compose.yml`:
   ```yaml
   JWT_ALGORITHM: HS256
   SECRET_KEY: your-random-string-minimum-32-chars
   ```

2. Recreate container:
   ```powershell
   docker-compose up -d app
   ```

### Switch to RS256 (Production)

1. Generate RSA key pair:
   ```bash
   # Private key
   openssl genrsa -out private_key.pem 2048
   
   # Public key
   openssl rsa -in private_key.pem -pubout -out public_key.pem
   ```

2. Update configuration:
   ```yaml
   JWT_ALGORITHM: RS256
   SECRET_KEY: |
     -----BEGIN RSA PRIVATE KEY-----
     ... your private key content ...
     -----END RSA PRIVATE KEY-----
   ```

3. For token verification in other services, share `public_key.pem`

---

## 🎯 Integration with Keycloak

When using Keycloak for authentication:

1. **Option A: Keycloak signs tokens (RS256)**
   - User authenticates with Keycloak
   - Keycloak returns JWT signed with RS256
   - Your app verifies with Keycloak's public key
   - Set `JWT_ALGORITHM=RS256` and configure public key

2. **Option B: App signs tokens (HS256)**
   - User authenticates in your app
   - Your app generates JWT with HS256
   - Simpler for internal authentication
   - Current configuration ✅

---

## 🧪 Testing

### Test JWT Token Generation

```powershell
# Test login to get a token
$body = @{
    email = "test@example.com"
    password = "password123"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri http://localhost:8000/api/v1/users/login `
    -Method POST -Headers @{"Content-Type"="application/json"} -Body $body

# Display token info
$response | ConvertTo-Json
```

### Decode JWT Token (jwt.io or CLI)

```bash
# Install jwt-cli: cargo install jwt-cli
jwt decode $token
```

---

## 🔍 Troubleshooting

### Error: "Could not deserialize key data"

**Cause:** Using RS256 with a simple string SECRET_KEY

**Solution:** Switch to HS256 or provide proper RSA key

```yaml
# Change this:
JWT_ALGORITHM: RS256
SECRET_KEY: simple-string  ❌

# To this:
JWT_ALGORITHM: HS256
SECRET_KEY: simple-string  ✅
```

### Error: "Invalid signature"

**Cause:** Token was signed with different key/algorithm

**Solutions:**
1. Check JWT_ALGORITHM matches what was used to sign
2. Verify SECRET_KEY is correct
3. Clear old tokens and generate new ones

---

## 📚 Token Structure

Example JWT payload:
```json
{
  "sub": "user-uuid-here",
  "email": "user@example.com",
  "role": "STUDENT",
  "exp": 1699999999,
  "iss": "http://keycloak:8080/realms/students-hub"
}
```

Fields:
- `sub`: Subject (user ID)
- `email`: User's email
- `role`: User's role
- `exp`: Expiration timestamp
- `iss`: Issuer

---

## 🔐 Security Best Practices

### For Development (HS256)
✅ Use long random SECRET_KEY (64+ characters)
✅ Never commit SECRET_KEY to git
✅ Use environment variables
✅ Rotate keys periodically

### For Production (RS256)
✅ Store private key securely (secrets manager)
✅ Use strong RSA keys (2048+ bits)
✅ Rotate keys with grace period
✅ Monitor token usage
✅ Implement token revocation
✅ Set reasonable expiration times

---

## 📖 References

- [JWT.io](https://jwt.io/) - JWT debugger
- [RFC 7519](https://tools.ietf.org/html/rfc7519) - JWT specification
- [python-jose](https://python-jose.readthedocs.io/) - Library used
- [HS256 vs RS256](https://community.auth0.com/t/jwt-signing-algorithms-rs256-vs-hs256/7720)

