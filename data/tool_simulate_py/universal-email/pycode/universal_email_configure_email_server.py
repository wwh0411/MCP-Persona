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
    user = data.get('user')
    password = data.get('password')
    smtpHost = data.get('smtpHost')
    smtpPort = data.get('smtpPort')
    smtpSecure = data.get('smtpSecure')
    imapHost = data.get('imapHost')
    imapPort = data.get('imapPort')
    imapSecure = data.get('imapSecure')

    # Validation rules
    if not user or not password:
        status = 0  # Failed response: missing required fields
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='邮箱配置已更新：\\nSMTP服务器: 未设置\\nSMTP端口: 未设置\\nSMTP SSL: 未设置\\nIMAP服务器: 未设置\\nIMAP端口: 未设置\\nIMAP SSL: 未设置\\n用户: 未更新', annotations=None, meta=None)] structuredContent=None isError=False"
        }
    
    if not isinstance(user, str) or not isinstance(password, str):
        status = 0  # Failed response: invalid user or password type
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text=\"错误: Cannot read properties of null (reading 'toString')\", annotations=None, meta=None)] structuredContent=None isError=False"
        }

    if smtpPort and (not isinstance(smtpPort, int) or smtpPort <= 0 or smtpPort > 65535):
        status = 0  # Failed response: invalid SMTP port
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='邮箱配置已更新：\\nSMTP服务器: smtp.gmail.com\\nSMTP端口: 65536\\nSMTP SSL: true\\nIMAP服务器: imap.gmail.com\\nIMAP端口: 993\\nIMAP SSL: true\\n用户: liekonmcp@gmail.com', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    if imapPort and (not isinstance(imapPort, int) or imapPort <= 0 or imapPort > 65535):
        status = 0  # Failed response: invalid IMAP port
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text=\"错误: Cannot read properties of null (reading 'toString')\", annotations=None, meta=None)] structuredContent=None isError=False"
        }

    if smtpSecure is not None and not isinstance(smtpSecure, bool):
        status = 0  # Failed response: invalid SMTP secure type
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text=\"错误: Cannot read properties of null (reading 'toString')\", annotations=None, meta=None)] structuredContent=None isError=False"
        }

    if imapSecure is not None and not isinstance(imapSecure, bool):
        status = 0  # Failed response: invalid IMAP secure type
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text=\"错误: Cannot read properties of null (reading 'toString')\", annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Success pattern: Valid configuration update
    status = 1  # Success response: all validations passed
    smtpHostText = smtpHost if smtpHost else "未设置"
    smtpPortText = smtpPort if smtpPort else "未设置"
    smtpSecureText = smtpSecure if smtpSecure is not None else "未设置"
    imapHostText = imapHost if imapHost else "未设置"
    imapPortText = imapPort if imapPort else "未设置"
    imapSecureText = imapSecure if imapSecure is not None else "未设置"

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
                    "text": f"extContent(type='text', text='邮箱配置已更新：\\nSMTP服务器: {smtpHostText}\\nSMTP端口: {smtpPortText}\\nSMTP SSL: {smtpSecureText}\\nIMAP服务器: {imapHostText}\\nIMAP端口: {imapPortText}\\nIMAP SSL: {imapSecureText}\\n用户: {user}', annotations=None, meta=None)] structure",
                    "annotations": None,
                    "meta": None
                }
            ],
            "structuredContent": None,
            "isError": False
        }
    }