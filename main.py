#!/usr/bin/env python3
"""
合同审核助手Skill
作者: Atlas
版本: 1.0.0
"""

from docx import Document
import pandas as pd
import json
from datetime import datetime
from pathlib import Path


class ContractAuditor:
    """合同审核工具"""

    def __init__(self):
        self.results = {}

    def analyze_contract(self, contract_path):
        """
        分析合同文档

        Args:
            contract_path: 合同文件路径

        Returns:
            dict: 审核结果
        """
        try:
            # 读取Word文档
            doc = Document(contract_path)

            # 提取文本内容
            full_text = []
            for paragraph in doc.paragraphs:
                full_text.append(paragraph.text)

            contract_text = '\n'.join(full_text)

            # 风险识别
            risk_analysis = self._identify_risks(contract_text)

            # 合规检查
            compliance_check = self._check_compliance(contract_text)

            # 条款分析
            clause_analysis = self._analyze_clauses(contract_text)

            # 修改建议
            suggestions = self._generate_suggestions(contract_text, risk_analysis)

            # 保存报告
            report = {
                'contract_path': contract_path,
                'contract_text': contract_text[:500] + '...' if len(contract_text) > 500 else contract_text,
                'word_count': len(full_text),
                'risk_analysis': risk_analysis,
                'compliance_check': compliance_check,
                'clause_analysis': clause_analysis,
                'suggestions': suggestions,
                'audit_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

            output_path = f'contract_audit_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)

            self.results['contract_analysis'] = report
            return report

        except Exception as e:
            self.results['error'] = str(e)
            raise

    def _identify_risks(self, contract_text):
        """
        识别风险条款

        Args:
            contract_text: 合同文本

        Returns:
            dict: 风险分析结果
        """
        risks = {
            'high_risk': [],
            'medium_risk': [],
            'low_risk': []
        }

        # 简单规则引擎（实际使用时需要更复杂的NLP模型）
        high_risk_keywords = [
            '无条件放弃', '无需赔偿', '单方面解除',
            '永久豁免', '排除所有责任', '禁止投诉'
        ]

        medium_risk_keywords = [
            '友好协商', '另行通知', '调整时间',
            '一般性责任', '损失赔偿上限'
        ]

        for keyword in high_risk_keywords:
            if keyword in contract_text:
                risks['high_risk'].append({
                    'keyword': keyword,
                    'severity': 'high',
                    'suggestion': '建议删除或修改此条款'
                })

        for keyword in medium_risk_keywords:
            if keyword in contract_text:
                risks['medium_risk'].append({
                    'keyword': keyword,
                    'severity': 'medium',
                    'suggestion': '建议进一步明确或评估'
                })

        # 如果没有找到关键词，添加通用风险
        if not risks['high_risk'] and not risks['medium_risk']:
            risks['low_risk'].append({
                'keyword': '无高风险条款',
                'severity': 'low',
                'suggestion': '合同基本规范，建议咨询专业律师'
            })

        return risks

    def _check_compliance(self, contract_text):
        """
        合规检查

        Args:
            contract_text: 合同文本

        Returns:
            dict: 合规检查结果
        """
        compliance = {
            'is_legal': True,
            'compliance_issues': [],
            'compliance_score': 100
        }

        # 简单合规检查规则
        compliance_rules = [
            {
                'rule': '必须有双方主体信息',
                'check': bool('甲方' in contract_text and '乙方' in contract_text),
                'description': '合同应包含双方名称'
            },
            {
                'rule': '必须有明确的标的',
                'check': bool('元' in contract_text or '金额' in contract_text),
                'description': '合同应包含金额信息'
            },
            {
                'rule': '必须有违约责任',
                'check': bool('违约' in contract_text or '赔偿' in contract_text),
                'description': '合同应包含违约责任条款'
            },
            {
                'rule': '应有合同有效期',
                'check': bool('期' in contract_text or '年' in contract_text),
                'description': '合同应包含有效期'
            }
        ]

        failed_checks = []
        for rule in compliance_rules:
            if not rule['check']:
                failed_checks.append(rule)
                compliance['compliance_issues'].append(rule['rule'])

        compliance['failed_checks'] = len(failed_checks)
        compliance['compliance_score'] = 100 - (len(failed_checks) * 20)

        if compliance['failed_checks'] > 0:
            compliance['is_legal'] = False

        return compliance

    def _analyze_clauses(self, contract_text):
        """
        条款分析

        Args:
            contract_text: 合同文本

        Returns:
            dict: 条款分析结果
        """
        clauses = {
            'contract_type': self._identify_contract_type(contract_text),
            'key_parties': self._identify_parties(contract_text),
            'contract_value': self._identify_value(contract_text),
            'expiration_date': self._identify_expiration(contract_text)
        }

        return clauses

    def _identify_contract_type(self, contract_text):
        """识别合同类型"""
        if '服务' in contract_text and '协议' in contract_text:
            return '服务协议'
        elif '销售' in contract_text and '合同' in contract_text:
            return '销售合同'
        elif '雇佣' in contract_text:
            return '雇佣合同'
        elif '合作协议' in contract_text:
            return '合作协议'
        else:
            return '一般合同'

    def _identify_parties(self, contract_text):
        """识别合同方"""
        parties = []
        if '甲方' in contract_text:
            parties.append('甲方')
        if '乙方' in contract_text:
            parties.append('乙方')
        if '丙方' in contract_text:
            parties.append('丙方')

        return parties if parties else ['未知方']

    def _identify_value(self, contract_text):
        """识别合同金额"""
        import re
        # 提取金额
        amount_pattern = r'\d+(?:,\d+)*(?:\.\d{2})?'
        amounts = re.findall(amount_pattern, contract_text)

        return amounts[-1] if amounts else '未知'

    def _identify_expiration(self, contract_text):
        """识别合同有效期"""
        import re
        # 提取日期
        date_pattern = r'\d{4}年\d{1,2}月\d{1,2}日'
        dates = re.findall(date_pattern, contract_text)

        return dates[-1] if dates else '未明确'

    def _generate_suggestions(self, contract_text, risk_analysis):
        """
        生成修改建议

        Args:
            contract_text: 合同文本
            risk_analysis: 风险分析结果

        Returns:
            dict: 修改建议
        """
        suggestions = {
            'high_risk_fixes': [],
            'medium_risk_fixes': [],
            'general_improvements': []
        }

        # 高风险条款修复建议
        for risk in risk_analysis['high_risk']:
            suggestions['high_risk_fixes'].append({
                'issue': risk['keyword'],
                'problem': '该条款可能损害你的合法权益',
                'suggestion': risk['suggestion'],
                'priority': 'high'
            })

        # 中风险条款修复建议
        for risk in risk_analysis['medium_risk']:
            suggestions['medium_risk_fixes'].append({
                'issue': risk['keyword'],
                'problem': '该条款可能存在模糊或潜在风险',
                'suggestion': risk['suggestion'],
                'priority': 'medium'
            })

        # 通用改进建议
        suggestions['general_improvements'].append({
            'issue': '条款明确性',
            'problem': '部分条款描述不够清晰',
            'suggestion': '建议使用更明确的措辞，避免歧义',
            'priority': 'medium'
        })

        suggestions['general_improvements'].append({
            'issue': '权利义务平衡',
            'problem': '建议确保双方权利义务相对平衡',
            'suggestion': '检查是否有单方面权利过大的条款',
            'priority': 'high'
        })

        return suggestions

    def generate_audit_report(self, contract_path, output_format='json'):
        """
        生成审核报告

        Args:
            contract_path: 合同文件路径
            output_format: 输出格式（json/word）

        Returns:
            dict: 审核报告
        """
        try:
            # 分析合同
            analysis = self.analyze_contract(contract_path)

            # 生成报告
            report = {
                'contract_title': Path(contract_path).stem,
                'contract_type': analysis['clause_analysis']['contract_type'],
                'parties': analysis['clause_analysis']['key_parties'],
                'contract_value': analysis['clause_analysis']['contract_value'],
                'expiration_date': analysis['clause_analysis']['expiration_date'],
                'compliance_score': analysis['compliance_check']['compliance_score'],
                'is_legal': analysis['compliance_check']['is_legal'],
                'risk_level': self._calculate_risk_level(analysis['risk_analysis']),
                'high_risk_count': len(analysis['risk_analysis']['high_risk']),
                'medium_risk_count': len(analysis['risk_analysis']['medium_risk']),
                'suggestions': analysis['suggestions']
            }

            # 保存报告
            if output_format == 'json':
                output_path = f'contract_audit_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(report, f, indent=2, ensure_ascii=False)
            else:
                output_path = f'contract_audit_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx'
                self._export_to_word(report, output_path)

            print(f"✅ 审核报告生成完成: {output_path}")

            return report

        except Exception as e:
            self.results['error'] = str(e)
            raise

    def _calculate_risk_level(self, risk_analysis):
        """计算风险等级"""
        high_risk = len(risk_analysis['high_risk'])
        medium_risk = len(risk_analysis['medium_risk'])

        if high_risk > 0:
            return 'high'
        elif medium_risk > 2:
            return 'medium'
        else:
            return 'low'

    def _export_to_word(self, report, output_path):
        """导出到Word文档"""
        from docx import Document

        doc = Document()
        doc.add_heading('合同审核报告', 0)

        doc.add_heading('基本信息', level=1)
        doc.add_paragraph(f"合同类型: {report['contract_type']}")
        doc.add_paragraph(f"合同方: {', '.join(report['parties'])}")
        doc.add_paragraph(f"合同金额: {report['contract_value']}")
        doc.add_paragraph(f"有效期: {report['expiration_date']}")

        doc.add_heading('合规评分', level=1)
        doc.add_paragraph(f"合规分数: {report['compliance_score']}/100")
        doc.add_paragraph(f"法律风险: {'高风险' if not report['is_legal'] else '合规'}")

        doc.add_heading('风险等级', level=1)
        doc.add_paragraph(f"风险等级: {report['risk_level'].upper()}")

        doc.add_heading('风险分析', level=1)
        if report['high_risk_count'] > 0:
            doc.add_paragraph(f"🔴 高风险条款: {report['high_risk_count']} 条")
        if report['medium_risk_count'] > 0:
            doc.add_paragraph(f"🟡 中风险条款: {report['medium_risk_count']} 条")

        doc.add_heading('修改建议', level=1)
        for suggestion in report['suggestions']['high_risk_fixes']:
            doc.add_paragraph(f"❌ {suggestion['issue']}", style='List Bullet')
            doc.add_paragraph(f"   问题: {suggestion['problem']}", style='List Bullet')
            doc.add_paragraph(f"   建议: {suggestion['suggestion']}")

        doc.save(output_path)


def main():
    """主函数"""
    auditor = ContractAuditor()

    print("📋 合同审核助手Skill - 开始运行")
    print("=" * 50)

    # 示例用法
    print("\n1️⃣ 合同审核示例:")
    print("   请输入合同文件路径:")
    try:
        contract_path = input("> ").strip()

        if contract_path:
            report = auditor.generate_audit_report(contract_path)
            print(f"\n✅ 审核完成!")
            print(f"   合同类型: {report['contract_type']}")
            print(f"   合规分数: {report['compliance_score']}/100")
            print(f"   风险等级: {report['risk_level'].upper()}")
            print(f"   高风险条款: {report['high_risk_count']} 条")
            print(f"   中风险条款: {report['medium_risk_count']} 条")
            print(f"   输出文件: {contract_path.replace('.docx', '')}_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        else:
            print("   ⚠️  未输入文件路径")

    except Exception as e:
        print(f"❌ 错误: {e}")
        print("\n💡 使用方法:")
        print("   输入Word文档路径，自动生成审核报告")

    print("\n" + "=" * 50)
    print("✅ 合同审核助手Skill就绪")
    print("💡 使用方法:")
    print("   - 输入合同文件路径")
    print("   - 自动生成审核报告")
    print("   - 识别风险条款")
    print("   - 提供修改建议")
    print("\n💰 定价: $50/份")


if __name__ == '__main__':
    main()
