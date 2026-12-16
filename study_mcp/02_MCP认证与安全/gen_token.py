"""
Authorization Server（简化版）
生成RSA 密钥对，用私钥签发 JWT Token，输出公钥和 Token 供另外两个文件使用。

以上代码注意如下几点：
1.模拟企业认证中心签发 JWT Token，在实际企业中，这一步通常由自建认证服务完成，Agent 通过登录接口获取 Token。
2.subject（sub）：Token 代表的主体身份，通常是用户 ID 或 Agent ID。MCP Server 验证通过后可以通过 AccessToken.client_id 获取这个值，实现"知道是谁在调用工具"。
3.issuer（iss）：签发方标识，是一个你自己定义的字符串或 URL。Server 端的 JWTVerifier 会严格比对，只有 iss 匹配的 Token 才被接受。这防止了"拿一个由其他认证中心签发的 Token 来冒充"。
4.audience（aud）：接收方标识，表示这个 Token 是签发给谁用的。Server 端会检查 Token 的 aud 中是否包含自己配置的值。这是防止 Token 跨服务滥用的关键机制：即使攻击者拿到了一个合法 Token，如果它不是签发给这个 MCP Server 的，也无法使用。

"""

from fastmcp.server.auth.providers.jwt import RSAKeyPair

# 1.生成 RSA 密钥对
key_pair = RSAKeyPair.generate()

private_key = key_pair.private_key.get_secret_value()  # 私钥，用于签发 Token（保密）
public_key = key_pair.public_key  # 公钥，用于验证 Token（可公开）

# 2.用私钥签发 JWT Token （create_token方法内已包含私钥的使用）
jwt_token = key_pair.create_token(
    subject="agent-011",  # sub: Token 代表的主体（这里是 Agent 的 ID）
    issuer="my-company-auth-server",  # iss: 签发方标识，Server 会校验此值
    audience="internal-mcp-server",  # aud: 接收方标识，表明 Token 是专门给这个 MCP Server 用的
    expires_in_seconds=3600,  # exp: Token 1 小时后过期
)

# 3.输出结果
print("=" * 70)
print("公钥：后续复制到 mcp_server.py 的 PUBLIC_KEY 变量中")
print("=" * 70)
print(public_key)
print()
print("=" * 70)
print("JWT Token：后续复制到 mcp_client.py 的 JWT_TOKEN 变量中")
print("=" * 70)
print(jwt_token)
print()
