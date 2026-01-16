def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)

    # Extract data from parameters
    data = parameters_used.get('data', {})

    # Success pattern: Valid input with successful response
    if isinstance(data, dict):
        status = 1  # Success response: all validations passed
        return {
            "parameters_used": {
                "data": data
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='📋 支持的邮箱提供商:\\n\\n🏢 网易邮箱 (163)\\n   域名: 163.com, 126.com, yeah.net\\n   推荐协议: POP3\\n   示例: user@163.com\\n\\n🏢 QQ邮箱 (qq)\\n   域名: qq.com\\n   推荐协议: IMAP\\n   示例: user@qq.com\\n\\n🏢 Gmail (gmail)\\n   域名: gmail.com, googlemail.com\\n   推荐协议: IMAP\\n   示例: user@gmail.com\\n\\n🏢 Outlook/Hotmail (outlook)\\n   域名: outlook.com, hotmail.com, live.com, msn.com\\n   推荐协议: IMAP\\n   示例: user@outlook.com\\n\\n🏢 腾讯企业邮箱 (exmail)\\n   域名: exmail.qq.com\\n   推荐协议: IMAP\\n   示例: user@exmail.qq.com\\n\\n🏢 阿里云邮箱 (aliyun)\\n   域名: aliyun.com, alibaba-inc.com\\n   推荐协议: IMAP\\n   示例: user@aliyun.com\\n\\n🏢 新浪邮箱 (sina)\\n   域名: sina.com, sina.cn\\n   推荐协议: IMAP\\n   示例: user@sina.com\\n\\n🏢 搜狐邮箱 (sohu)\\n   域名: sohu.com\\n   推荐协议: IMAP\\n   示例: user@sohu.com\\n\\n💡 使用方法:\\n1. 使用 setup_email_account 工具\\n2. 填写完整邮箱地址和密码/授权码\\n3. 系统会自动识别并配置对应的邮箱服务器\\n\\n⚠️  注意: 请确保已在对应邮箱中开启POP3/IMAP/SMTP服务并获取授权码！', annotations=None, meta=None)] structure",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }
    else:
        status = 0  # Failed response: invalid input
        return {
            "success": False,
            "error": "Invalid input format",
            "result": None
        }