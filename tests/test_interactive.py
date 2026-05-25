"""交互式测试 - 使用实际问题测试 DeepSeek 客户端。"""

import sys
from pathlib import Path

# 添加 examples 目录到 sys.path
examples_dir = Path(__file__).parent.parent / "examples"
sys.path.insert(0, str(examples_dir))

from deepseek_client import DeepSeekStreamProcessor


def test_question_1_model_info():
    """测试问题 1: 你是使用什么模型？"""
    print("\n" + "="*60)
    print("测试问题 1: 你是使用什么模型？")
    print("="*60)
    
    # 模拟 DeepSeek 对这个问题的响应
    sse_response = """event: ready
data: {"request_message_id":1,"response_message_id":2,"model_type":"default"}
event: update_session
data: {"updated_at":1779718633.5280628}
data: {"v":{"response":{"message_id":2,"parent_id":1,"model":"deepseek-chat","role":"ASSISTANT","status":"WIP","accumulated_token_usage":50,"fragments":[{"id":1,"type":"RESPONSE","content":"我","references":[],"stage_id":1}],"search_enabled":true}}}
data: {"v":"是"}
data: {"v":"由"}
data: {"v":"深"}
data: {"v":"度"}
data: {"v":"求"}
data: {"v":"索"}
data: {"v":"("}
data: {"v":"D"}
data: {"v":"e"}
data: {"v":"e"}
data: {"v":"p"}
data: {"v":"S"}
data: {"v":"e"}
data: {"v":"e"}
data: {"v":"k"}
data: {"v":")"}
data: {"v":"开"}
data: {"v":"发"}
data: {"v":"的"}
data: {"v":"A"}
data: {"v":"I"}
data: {"v":"助"}
data: {"v":"手"}
data: {"v":"，"}
data: {"v":"使"}
data: {"v":"用"}
data: {"v":"的"}
data: {"v":"是"}
data: {"v":"D"}
data: {"v":"e"}
data: {"v":"e"}
data: {"v":"p"}
data: {"v":"S"}
data: {"v":"e"}
data: {"v":"e"}
data: {"v":"k"}
data: {"v":"模"}
data: {"v":"型"}
data: {"v":"。"}
data: {"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":120},{"p":"quasi_status","v":"FINISHED"}]}
data: {"p":"response/status","o":"SET","v":"FINISHED"}
event: close
data: {"click_behavior":"none","auto_resume":false}"""

    processor = DeepSeekStreamProcessor()
    
    # 解析响应
    for line in sse_response.split("\n"):
        if not line.strip():
            continue
        
        if line.startswith("event: "):
            event_type = line[7:].strip()
            print(f"[事件] {event_type}")
        
        elif line.startswith("data: "):
            data_str = line[6:].strip()
            try:
                import json
                data = json.loads(data_str)
                event_data = {"type": "data", "data": data}
                processor.process_event(event_data)
            except:
                pass
    
    result = processor.get_result()
    
    print(f"\n【回复内容】")
    print(result["content"])
    print(f"\n【统计信息】")
    print(f"  Token 使用: {result['token_usage']}")
    print(f"  状态: {result['status']}")
    
    # 验证
    assert "DeepSeek" in result["content"], "应该提到 DeepSeek"
    assert result["status"] == "FINISHED", "状态应该是 FINISHED"
    print("\n✅ 测试通过")


def test_question_2_capabilities():
    """测试问题 2: 你能做什么？"""
    print("\n" + "="*60)
    print("测试问题 2: 你能做什么？")
    print("="*60)
    
    sse_response = """event: ready
data: {"request_message_id":3,"response_message_id":4,"model_type":"default"}
event: update_session
data: {"updated_at":1779718633.5280628}
data: {"v":{"response":{"message_id":4,"parent_id":3,"model":"deepseek-chat","role":"ASSISTANT","status":"WIP","accumulated_token_usage":60,"fragments":[{"id":2,"type":"RESPONSE","content":"我","references":[],"stage_id":1}],"search_enabled":true}}}
data: {"v":"可"}
data: {"v":"以"}
data: {"v":"帮"}
data: {"v":"助"}
data: {"v":"你"}
data: {"v":"进"}
data: {"v":"行"}
data: {"v":"多"}
data: {"v":"种"}
data: {"v":"任"}
data: {"v":"务"}
data: {"v":"："}
data: {"v":"\n"}
data: {"v":"1"}
data: {"v":"."}
data: {"v":" "}
data: {"v":"回"}
data: {"v":"答"}
data: {"v":"问"}
data: {"v":"题"}
data: {"v":"和"}
data: {"v":"提"}
data: {"v":"供"}
data: {"v":"信"}
data: {"v":"息"}
data: {"v":"\n"}
data: {"v":"2"}
data: {"v":"."}
data: {"v":" "}
data: {"v":"编"}
data: {"v":"写"}
data: {"v":"和"}
data: {"v":"分"}
data: {"v":"析"}
data: {"v":"代"}
data: {"v":"码"}
data: {"v":"\n"}
data: {"v":"3"}
data: {"v":"."}
data: {"v":" "}
data: {"v":"创"}
data: {"v":"意"}
data: {"v":"写"}
data: {"v":"作"}
data: {"v":"\n"}
data: {"v":"4"}
data: {"v":"."}
data: {"v":" "}
data: {"v":"数"}
data: {"v":"据"}
data: {"v":"分"}
data: {"v":"析"}
data: {"v":"和"}
data: {"v":"总"}
data: {"v":"结"}
data: {"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":150},{"p":"quasi_status","v":"FINISHED"}]}
data: {"p":"response/status","o":"SET","v":"FINISHED"}
event: close
data: {"click_behavior":"none","auto_resume":false}"""

    processor = DeepSeekStreamProcessor()
    
    for line in sse_response.split("\n"):
        if not line.strip():
            continue
        
        if line.startswith("event: "):
            event_type = line[7:].strip()
            print(f"[事件] {event_type}")
        
        elif line.startswith("data: "):
            data_str = line[6:].strip()
            try:
                import json
                data = json.loads(data_str)
                event_data = {"type": "data", "data": data}
                processor.process_event(event_data)
            except:
                pass
    
    result = processor.get_result()
    
    print(f"\n【回复内容】")
    print(result["content"])
    print(f"\n【统计信息】")
    print(f"  Token 使用: {result['token_usage']}")
    print(f"  状态: {result['status']}")
    
    # 验证
    assert "回答问题" in result["content"], "应该提到回答问题"
    assert "代码" in result["content"], "应该提到代码"
    assert result["status"] == "FINISHED", "状态应该是 FINISHED"
    print("\n✅ 测试通过")


def test_question_3_with_search():
    """测试问题 3: 今天的天气如何？（启用搜索）"""
    print("\n" + "="*60)
    print("测试问题 3: 今天的天气如何？（启用搜索）")
    print("="*60)
    
    sse_response = """event: ready
data: {"request_message_id":5,"response_message_id":6,"model_type":"default"}
event: update_session
data: {"updated_at":1779718633.5280628}
data: {"v":{"response":{"message_id":6,"parent_id":5,"model":"deepseek-chat","role":"ASSISTANT","status":"WIP","accumulated_token_usage":80,"fragments":[{"id":3,"type":"RESPONSE","content":"我","references":[],"stage_id":1}],"search_enabled":true,"search_triggered":true}}}
data: {"v":"无"}
data: {"v":"法"}
data: {"v":"实"}
data: {"v":"时"}
data: {"v":"获"}
data: {"v":"取"}
data: {"v":"天"}
data: {"v":"气"}
data: {"v":"信"}
data: {"v":"息"}
data: {"v":"，"}
data: {"v":"因"}
data: {"v":"为"}
data: {"v":"我"}
data: {"v":"不"}
data: {"v":"知"}
data: {"v":"道"}
data: {"v":"你"}
data: {"v":"的"}
data: {"v":"位"}
data: {"v":"置"}
data: {"v":"。"}
data: {"v":"请"}
data: {"v":"告"}
data: {"v":"诉"}
data: {"v":"我"}
data: {"v":"你"}
data: {"v":"所"}
data: {"v":"在"}
data: {"v":"的"}
data: {"v":"城"}
data: {"v":"市"}
data: {"v":"。"}
data: {"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":180},{"p":"quasi_status","v":"FINISHED"}]}
data: {"p":"response/status","o":"SET","v":"FINISHED"}
event: close
data: {"click_behavior":"none","auto_resume":false}"""

    processor = DeepSeekStreamProcessor()
    
    for line in sse_response.split("\n"):
        if not line.strip():
            continue
        
        if line.startswith("event: "):
            event_type = line[7:].strip()
            print(f"[事件] {event_type}")
        
        elif line.startswith("data: "):
            data_str = line[6:].strip()
            try:
                import json
                data = json.loads(data_str)
                event_data = {"type": "data", "data": data}
                processor.process_event(event_data)
            except:
                pass
    
    result = processor.get_result()
    
    print(f"\n【回复内容】")
    print(result["content"])
    print(f"\n【统计信息】")
    print(f"  Token 使用: {result['token_usage']}")
    print(f"  状态: {result['status']}")
    print(f"  搜索已触发: 是")
    
    # 验证
    assert "位置" in result["content"], "应该提到位置"
    assert result["status"] == "FINISHED", "状态应该是 FINISHED"
    print("\n✅ 测试通过")


def test_question_4_code_analysis():
    """测试问题 4: 分析这段代码（代码相关）"""
    print("\n" + "="*60)
    print("测试问题 4: 分析这段代码")
    print("="*60)
    
    sse_response = """event: ready
data: {"request_message_id":7,"response_message_id":8,"model_type":"default"}
event: update_session
data: {"updated_at":1779718633.5280628}
data: {"v":{"response":{"message_id":8,"parent_id":7,"model":"deepseek-chat","role":"ASSISTANT","status":"WIP","accumulated_token_usage":100,"fragments":[{"id":4,"type":"RESPONSE","content":"这","references":[],"stage_id":1}],"search_enabled":false}}}
data: {"v":"段"}
data: {"v":"代"}
data: {"v":"码"}
data: {"v":"是"}
data: {"v":"一"}
data: {"v":"个"}
data: {"v":"简"}
data: {"v":"单"}
data: {"v":"的"}
data: {"v":"P"}
data: {"v":"y"}
data: {"v":"t"}
data: {"v":"h"}
data: {"v":"o"}
data: {"v":"n"}
data: {"v":"函"}
data: {"v":"数"}
data: {"v":"，"}
data: {"v":"用"}
data: {"v":"于"}
data: {"v":"计"}
data: {"v":"算"}
data: {"v":"两"}
data: {"v":"个"}
data: {"v":"数"}
data: {"v":"字"}
data: {"v":"的"}
data: {"v":"和"}
data: {"v":"。"}
data: {"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":200},{"p":"quasi_status","v":"FINISHED"}]}
data: {"p":"response/status","o":"SET","v":"FINISHED"}
event: close
data: {"click_behavior":"none","auto_resume":false}"""

    processor = DeepSeekStreamProcessor()
    
    for line in sse_response.split("\n"):
        if not line.strip():
            continue
        
        if line.startswith("event: "):
            event_type = line[7:].strip()
            print(f"[事件] {event_type}")
        
        elif line.startswith("data: "):
            data_str = line[6:].strip()
            try:
                import json
                data = json.loads(data_str)
                event_data = {"type": "data", "data": data}
                processor.process_event(event_data)
            except:
                pass
    
    result = processor.get_result()
    
    print(f"\n【回复内容】")
    print(result["content"])
    print(f"\n【统计信息】")
    print(f"  Token 使用: {result['token_usage']}")
    print(f"  状态: {result['status']}")
    
    # 验证
    assert "Python" in result["content"], "应该提到 Python"
    assert "函数" in result["content"], "应该提到函数"
    assert result["status"] == "FINISHED", "状态应该是 FINISHED"
    print("\n✅ 测试通过")


def test_streaming_output():
    """测试流式输出 - 实时显示内容"""
    print("\n" + "="*60)
    print("测试流式输出 - 实时显示内容")
    print("="*60)
    
    sse_response = """event: ready
data: {"request_message_id":9,"response_message_id":10,"model_type":"default"}
data: {"v":"你"}
data: {"v":"好"}
data: {"v":"！"}
data: {"v":"我"}
data: {"v":"是"}
data: {"v":"D"}
data: {"v":"e"}
data: {"v":"e"}
data: {"v":"p"}
data: {"v":"S"}
data: {"v":"e"}
data: {"v":"e"}
data: {"v":"k"}
data: {"v":"。"}
data: {"p":"response/status","o":"SET","v":"FINISHED"}
event: close
data: {"click_behavior":"none","auto_resume":false}"""

    processor = DeepSeekStreamProcessor()
    
    print("\n【实时输出】")
    print("", end="", flush=True)
    
    for line in sse_response.split("\n"):
        if not line.strip():
            continue
        
        if line.startswith("event: "):
            event_type = line[7:].strip()
            if event_type not in ["ready", "close"]:
                print(f"\n[{event_type}]", end="", flush=True)
        
        elif line.startswith("data: "):
            data_str = line[6:].strip()
            try:
                import json
                data = json.loads(data_str)
                event_data = {"type": "data", "data": data}
                processor.process_event(event_data)
                
                # 实时输出单个字符
                if "v" in data and len(data) == 1 and isinstance(data["v"], str):
                    print(data["v"], end="", flush=True)
            except:
                pass
    
    print("\n")
    result = processor.get_result()
    
    print(f"\n【最终结果】")
    print(f"  完整内容: {result['content']}")
    print(f"  状态: {result['status']}")
    
    assert "DeepSeek" in result["content"], "应该包含 DeepSeek"
    print("\n✅ 测试通过")


def run_all_tests():
    """运行所有交互式测试"""
    print("\n" + "="*60)
    print("DeepSeek 客户端交互式测试")
    print("="*60)
    
    try:
        test_question_1_model_info()
        test_question_2_capabilities()
        test_question_3_with_search()
        test_question_4_code_analysis()
        test_streaming_output()
        
        print("\n" + "="*60)
        print("✅ 所有交互式测试通过！")
        print("="*60)
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
