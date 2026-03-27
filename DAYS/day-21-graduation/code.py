#!/usr/bin/env python3
"""
Day 21: 毕业典礼 — README 生成器和项目整理工具
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

# ============================================================
# 第一部分：README 生成器
# ============================================================

class READMEGenerator:
    """项目 README 生成器"""
    
    def __init__(self, project_name: str, description: str = ""):
        self.project_name = project_name
        self.description = description or f"{project_name} - AI Agent 项目"
        self.sections = {}
        self.badges = []
        self.features = []
        self.tech_stack = []
        self.installation_steps = []
        self.usage_examples = []
        self.contributors = []
        self.license = "MIT"
    
    def add_badge(self, label: str, message: str, color: str = "green", 
                  link: str = "", badge_type: str = "shields"):
        """添加徽章"""
        if badge_type == "shields":
            badge_url = f"https://img.shields.io/badge/{label}-{message}-{color}.svg"
        else:
            badge_url = f"https://badgen.net/badge/{label}/{message}/{color}"
        
        if link:
            self.badges.append(f"[![{label}]({badge_url})]({link})")
        else:
            self.badges.append(f"![{label}]({badge_url})")
    
    def add_feature(self, feature: str):
        """添加功能特性"""
        self.features.append(f"- {feature}")
    
    def add_tech(self, name: str, url: str = "", version: str = ""):
        """添加技术栈"""
        if url:
            text = f"[{name}]({url})"
        else:
            text = name
        
        if version:
            text += f" {version}"
        
        self.tech_stack.append(f"- {text}")
    
    def add_installation_step(self, step: str, code: str = ""):
        """添加安装步骤"""
        self.installation_steps.append({
            "step": step,
            "code": code
        })
    
    def add_usage_example(self, title: str, code: str, description: str = ""):
        """添加使用示例"""
        self.usage_examples.append({
            "title": title,
            "code": code,
            "description": description
        })
    
    def generate(self) -> str:
        """生成 README"""
        lines = []
        
        # 标题
        lines.append(f"# {self.project_name}")
        lines.append("")
        lines.append(self.description)
        lines.append("")
        
        # 徽章
        if self.badges:
            lines.append(" ".join(self.badges))
            lines.append("")
        
        # 功能特性
        if self.features:
            lines.append("## 🎯 功能特性")
            lines.append("")
            lines.extend(self.features)
            lines.append("")
        
        # 技术栈
        if self.tech_stack:
            lines.append("## 🛠️ 技术栈")
            lines.append("")
            lines.extend(self.tech_stack)
            lines.append("")
        
        # 快速开始
        lines.append("## 🚀 快速开始")
        lines.append("")
        
        if self.installation_steps:
            for item in self.installation_steps:
                lines.append(f"### {item['step']}")
                lines.append("")
                if item['code']:
                    lines.append("```bash")
                    lines.append(item['code'])
                    lines.append("```")
                lines.append("")
        
        # 使用示例
        if self.usage_examples:
            lines.append("## 📖 使用示例")
            lines.append("")
            
            for example in self.usage_examples:
                lines.append(f"### {example['title']}")
                if example['description']:
                    lines.append("")
                    lines.append(example['description'])
                lines.append("")
                lines.append("```python")
                lines.append(example['code'])
                lines.append("```")
                lines.append("")
        
        # 项目结构
        lines.append("## 📁 项目结构")
        lines.append("")
        lines.append("```")
        lines.append(f"{self.project_name}/")
        lines.append("├── src/              # 源代码")
        lines.append("├── tests/            # 测试")
        lines.append("├── docs/             # 文档")
        lines.append("├── scripts/          # 脚本")
        lines.append("├── requirements.txt  # 依赖")
        lines.append("├── Dockerfile        # Docker")
        lines.append("└── README.md         # 本文件")
        lines.append("```")
        lines.append("")
        
        # 配置说明
        lines.append("## ⚙️ 配置")
        lines.append("")
        lines.append("```bash")
        lines.append("# 环境变量")
        lines.append("cp .env.example .env")
        lines.append("# 编辑 .env 填入配置")
        lines.append("```")
        lines.append("")
        
        # 测试
        lines.append("## 🧪 测试")
        lines.append("")
        lines.append("```bash")
        lines.append("# 运行所有测试")
        lines.append("pytest")
        lines.append("")
        lines.append("# 运行带覆盖率")
        lines.append("pytest --cov=src")
        lines.append("```")
        lines.append("")
        
        # 贡献
        lines.append("## 🤝 贡献")
        lines.append("")
        lines.append("欢迎提交 Issue 和 Pull Request！")
        lines.append("")
        
        # 致谢
        lines.append("## 🙏 致谢")
        lines.append("")
        lines.append("感谢以下开源项目：")
        lines.append("- [LangChain](https://github.com/langchain-ai/langchain)")
        lines.append("- [FastAPI](https://github.com/tiangolo/fastapi)")
        lines.append("- [Docker](https://www.docker.com/)")
        lines.append("")
        
        # 许可证
        lines.append("## 📄 许可证")
        lines.append("")
        lines.append(f"This project is licensed under the {self.license} License.")
        lines.append("")
        
        # 结尾
        lines.append("---")
        lines.append("")
        lines.append(f"*Made with ❤️ by AI Agent Developer Course | {datetime.now().year}*")
        
        return "\n".join(lines)


# ============================================================
# 第二部分：项目检查器
# ============================================================

class ProjectChecker:
    """项目完整性检查器"""
    
    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.issues = []
        self.warnings = []
        self.checks = []
    
    def check_required_files(self):
        """检查必需文件"""
        required = [
            ("README.md", "README 文件"),
            ("requirements.txt", "依赖文件"),
            ("src/__init__.py", "源代码目录"),
            (".gitignore", "Git 忽略文件"),
        ]
        
        for file_path, desc in required:
            full_path = self.project_path / file_path
            if full_path.exists():
                self.checks.append(f"✅ {desc} 存在")
            else:
                self.issues.append(f"❌ {desc} 缺失: {file_path}")
    
    def check_docker(self):
        """检查 Docker 配置"""
        docker_files = [
            "Dockerfile",
            "docker-compose.yml",
            ".dockerignore"
        ]
        
        all_exist = True
        for f in docker_files:
            if not (self.project_path / f).exists():
                all_exist = False
        
        if all_exist:
            self.checks.append("✅ Docker 配置完整")
        else:
            self.warnings.append("⚠️ Docker 配置不完整")
    
    def check_readme_quality(self):
        """检查 README 质量"""
        readme_path = self.project_path / "README.md"
        
        if not readme_path.exists():
            return
        
        content = readme_path.read_text()
        
        # 检查基本要素
        checks = [
            (len(content) > 500, "README 内容充实"),
            ("##" in content, "包含章节标题"),
            ("```" in content, "包含代码块"),
            ("pip install" in content.lower(), "包含安装说明"),
            ("license" in content.lower(), "包含许可证说明"),
            ("!" in content, "包含徽章/图片"),
        ]
        
        for passed, desc in checks:
            if passed:
                self.checks.append(f"✅ README: {desc}")
            else:
                self.warnings.append(f"⚠️ README: 缺少 {desc}")
    
    def check_git(self):
        """检查 Git 状态"""
        git_path = self.project_path / ".git"
        if git_path.exists():
            self.checks.append("✅ Git 仓库已初始化")
        else:
            self.warnings.append("⚠️ Git 仓库未初始化")
    
    def check_tests(self):
        """检查测试"""
        tests_path = self.project_path / "tests"
        if tests_path.exists() and list(tests_path.glob("test_*.py")):
            self.checks.append("✅ 测试文件存在")
        else:
            self.warnings.append("⚠️ 测试文件缺失")
    
    def check_env(self):
        """检查环境配置"""
        env_example = self.project_path / ".env.example"
        if env_example.exists():
            self.checks.append("✅ 环境变量示例存在")
        else:
            self.warnings.append("⚠️ 建议添加 .env.example")
    
    def run_all_checks(self):
        """运行所有检查"""
        print("=" * 60)
        print("🔍 项目完整性检查")
        print("=" * 60)
        
        self.check_required_files()
        self.check_docker()
        self.check_readme_quality()
        self.check_git()
        self.check_tests()
        self.check_env()
        
        # 输出结果
        print("\n✅ 检查项:")
        for check in self.checks:
            print(f"  {check}")
        
        if self.warnings:
            print("\n⚠️ 警告:")
            for warning in self.warnings:
                print(f"  {warning}")
        
        if self.issues:
            print("\n❌ 问题:")
            for issue in self.issues:
                print(f"  {issue}")
        
        print("\n" + "=" * 60)
        
        if not self.issues and not self.warnings:
            print("🎉 项目检查全部通过！")
        elif not self.issues:
            print("✅ 项目基本完整，建议处理警告")
        else:
            print("❌ 项目有问题，请修复后再提交")
        
        return len(self.issues) == 0


# ============================================================
# 第三部分：GitHub 准备脚本
# ============================================================

GITHUB_CHECKLIST = """
# GitHub 项目准备清单

## 1. 仓库设置 ✅❌
- [ ] GitHub 创建新仓库
- [ ] 添加仓库描述
- [ ] 选择开源许可证 (MIT/Apache 2.0)
- [ ] 添加 .gitignore (Python)

## 2. 代码检查 ✅❌
- [ ] 代码格式化 (black/isort)
- [ ] 代码检查 (ruff/pylint)
- [ ] 单元测试 (pytest)
- [ ] 覆盖率 > 60%

## 3. 文档准备 ✅❌
- [ ] README.md 完整
- [ ] LICENSE 文件
- [ ] CONTRIBUTING.md (可选)
- [ ] CHANGELOG.md (可选)

## 4. Git 操作 ✅❌
```bash
git init
git add .
git commit -m "Initial commit: 项目骨架"
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

## 5. GitHub Actions CI ✅❌
- [ ] 添加 CI 工作流
- [ ] 配置代码覆盖率
- [ ] 添加徽章到 README

## 6. 发布准备 ✅❌
- [ ] 版本号 (v1.0.0)
- [ ] GitHub Release
- [ ] Docker Hub (可选)

## 7. 社交分享 ✅❌
- [ ] 写技术博客
- [ ] 分享到社交媒体
- [ ] 提交到相关社区
"""


SOCIAL_POST_TEMPLATE = """
🎉 我完成了 #AI Agent开发者21天修炼 课程！

项目：{project_name}
技术栈：{tech_stack}
亮点：{highlights}

{project_url}

#AI #ChatGPT #LangChain #Python #开发者
"""


# ============================================================
# 第四部分：主程序
# ============================================================

def generate_sample_readme(project_name: str) -> str:
    """生成示例 README"""
    generator = READMEGenerator(
        project_name=project_name,
        description="一个基于 LangChain 和 RAG 的智能对话 Agent"
    )
    
    # 添加徽章
    generator.add_badge("Python", "3.11", "blue", "https://python.org")
    generator.add_badge("License", "MIT", "green", "")
    generator.add_badge("Build", "Passing", "brightgreen", "")
    generator.add_badge("Docker", "Ready", "blue", "https://docker.com")
    
    # 添加功能
    generator.add_feature("🤖 智能对话：基于 RAG 的知识库问答")
    generator.add_feature("💬 多轮对话：支持上下文记忆")
    generator.add_feature("🎭 情感识别：感知用户情绪")
    generator.add_feature("🔧 工具调用：支持自定义工具")
    generator.add_feature("📊 监控面板：实时性能指标")
    
    # 添加技术栈
    generator.add_tech("Python", "https://python.org", "3.11")
    generator.add_tech("FastAPI", "https://fastapi.tiangolo.com/")
    generator.add_tech("LangChain", "https://github.com/langchain-ai/langchain")
    generator.add_tech("ChromaDB", "https://github.com/chroma-core/chroma")
    generator.add_tech("Docker", "https://www.docker.com/")
    
    # 安装步骤
    generator.add_installation_step(
        "克隆项目",
        f"git clone https://github.com/YOUR_USERNAME/{project_name}.git\ncd {project_name}"
    )
    
    generator.add_installation_step(
        "安装依赖",
        "pip install -r requirements.txt"
    )
    
    generator.add_installation_step(
        "配置环境变量",
        "cp .env.example .env\n# 编辑 .env 填入 API Key"
    )
    
    generator.add_installation_step(
        "启动服务",
        "python src/main.py"
    )
    
    # 使用示例
    generator.add_usage_example(
        "基本对话",
        '''from agent import Agent

agent = Agent()
response = agent.chat("你好，请介绍一下你自己")
print(response.answer)''',
        "与 Agent 进行自然语言对话"
    )
    
    return generator.generate()


def main():
    """主函数"""
    print("=" * 60)
    print("🎓 Day 21: 毕业典礼 - 项目整理工具")
    print("=" * 60)
    
    import argparse
    parser = argparse.ArgumentParser(description="Day 21 工具集")
    parser.add_argument("--generate-readme", metavar="NAME", 
                       help="生成示例 README")
    parser.add_argument("--check", metavar="PATH",
                       help="检查项目完整性")
    parser.add_argument("--checklist", action="store_true",
                       help="显示 GitHub 准备清单")
    parser.add_argument("--social-post", metavar="NAME",
                       help="生成社交媒体发帖模板")
    
    args = parser.parse_args()
    
    if args.generate_readme:
        print("\n📝 生成 README...")
        readme = generate_sample_readme(args.generate_readme)
        output_path = Path(args.generate_readreadme) / "README_GENERATED.md"
        output_path.write_text(readme)
        print(f"✅ README 已生成: {output_path}")
    
    elif args.check:
        print("\n🔍 检查项目...")
        checker = ProjectChecker(Path(args.check))
        checker.run_all_checks()
    
    elif args.checklist:
        print("\n📋 GitHub 准备清单:")
        print(GITHUB_CHECKLIST)
    
    elif args.social_post:
        print("\n📢 社交媒体发帖模板:")
        post = SOCIAL_POST_TEMPLATE.format(
            project_name=args.social_post,
            tech_stack="LangChain + FastAPI + Docker",
            highlights="RAG 知识库 + 多轮对话 + 情感分析",
            project_url="https://github.com/YOUR_USERNAME/REPO"
        )
        print(post)
    
    else:
        print("""
🎓 Day 21 工具集

使用方式:
  --generate-readme NAME    生成 README 示例
  --check PATH              检查项目完整性
  --checklist               显示 GitHub 准备清单
  --social-post NAME         生成社交媒体发帖模板

示例:
  python code.py --generate-readme my-agent
  python code.py --check .
  python code.py --checklist
  python code.py --social-post "智能客服机器人"
""")
        
        print("\n" + "=" * 60)
        print("🎉 恭喜完成 AI Agent 开发者21天修炼！")
        print("=" * 60)
        
        print("""
📚 课程总结:
   ✅ Week 1: 基础入门 - Prompt、RAG、对话设计
   ✅ Week 2: 工具集成 - 浏览器、代码执行、记忆
   ✅ Week 3: 生产部署 - Docker、部署、监控、优化

🚀 下一步:
   1. 完善项目 README
   2. 提交到 GitHub
   3. 写一篇技术博客
   4. 分享到社交媒体

💪 祝你在 AI 开发道路上越走越远！
""")


if __name__ == "__main__":
    main()
