import os
import shutil
from pathlib import Path

class SafeCleanup:
    def __init__(self):
        self.backup_dir = 'static_backup_' + datetime.now().strftime('%Y%m%d_%H%M%S')
        self.deleted_files = []
        
    def backup_and_delete(self, file_path):
        """安全备份并删除文件"""
        if not os.path.exists(file_path):
            print(f"⚠️ 文件不存在: {file_path}")
            return False
        
        # 创建备份目录
        backup_path = os.path.join(self.backup_dir, file_path)
        os.makedirs(os.path.dirname(backup_path), exist_ok=True)
        
        # 备份文件
        shutil.copy2(file_path, backup_path)
        print(f"✅ 已备份: {file_path} -> {backup_path}")
        
        # 删除文件
        os.remove(file_path)
        self.deleted_files.append(file_path)
        print(f"🗑️ 已删除: {file_path}")
        
        return True
    
    def cleanup_duplicate_bootstrap(self):
        """清理重复的Bootstrap文件"""
        print("\n🔧 清理重复的Bootstrap文件...")
        
        # 删除重复的bootstrap.css（使用static2版本）
        self.backup_and_delete('static/css/bootstrap.min.css')
        self.backup_and_delete('static/js/bootstrap.bundle.min.js')
        
        # 删除未使用的字体图标
        font_files = [
            'static/font/bootstrap-icons-1.11.3/folder-check.svg',
            'static/font/bootstrap-icons-1.11.3/folder-fill.svg',
            'static/font/bootstrap-icons-1.11.3/folder-minus.svg',
            'static/font/bootstrap-icons-1.11.3/folder-plus.svg',
            'static/font/bootstrap-icons-1.11.3/folder-symlink-fill.svg',
            'static/font/bootstrap-icons-1.11.3/folder-symlink.svg',
            'static/font/bootstrap-icons-1.11.3/folder-x.svg',
            'static/font/bootstrap-icons-1.11.3/folder.svg',
            'static/font/bootstrap-icons-1.11.3/folder2-open.svg',
            'static/font/bootstrap-icons-1.11.3/folder2.svg',
            'static/font/bootstrap-icons-1.11.3/type-bold.svg',
        ]
        
        for font_file in font_files:
            self.backup_and_delete(font_file)
    
    def cleanup_unused_plugins(self):
        """清理可能未使用的插件"""
        print("\n🔧 清理可能未使用的插件...")
        
        unused_plugins = [
            'static/static2/css/animate.min.css',
            'static/static2/css/owl.carousel.min.css',
            'static/static2/js/imagesloaded.pkgd.min.js',
            'static/static2/js/isotope.pkgd.min.js',
            'static/static2/js/jquery.magnific-popup.min.js',
            'static/static2/js/jquery.nice-select.min.js',
            'static/static2/js/metismenu.min.js',
            'static/static2/js/owl.carousel.min.js',
            'static/static2/js/wow.min.js',
        ]
        
        for plugin in unused_plugins:
            self.backup_and_delete(plugin)
    
    def check_and_clean_jquery(self):
        """检查并清理jQuery版本"""
        print("\n🔧 统一jQuery版本...")
        
        # 保留 static2/js/jquery-3.5.1.min.js
        # 检查其他jQuery文件
        jquery_files = [
            'static/moban3007/js/jquery-3.3.1.min.js',
            'static/static2/js/jquery-ui.js',
        ]
        
        for jquery_file in jquery_files:
            if os.path.exists(jquery_file):
                print(f"📝 发现jQuery文件: {jquery_file}")
                # 建议移动到备份，而不是直接删除
                self.backup_and_delete(jquery_file)
    
    def run(self):
        """执行清理"""
        print("🚀 开始安全清理...")
        
        # 创建备份目录
        os.makedirs(self.backup_dir, exist_ok=True)
        
        # 执行清理步骤
        self.cleanup_duplicate_bootstrap()
        self.cleanup_unused_plugins()
        self.check_and_clean_jquery()
        
        # 生成报告
        self.generate_report()
    
    def generate_report(self):
        """生成清理报告"""
        print("\n📊 清理完成!")
        print("=" * 50)
        print(f"备份目录: {self.backup_dir}")
        print(f"删除文件数: {len(self.deleted_files)}")
        
        if self.deleted_files:
            print("\n🗑️ 已删除的文件:")
            for file in self.deleted_files:
                print(f"  - {file}")
        
        print("\n💡 下一步:")
        print("1. 测试所有页面功能是否正常")
        print("2. 如果发现问题，从备份恢复文件")
        print(f"3. 备份位置: {self.backup_dir}")

if __name__ == "__main__":
    from datetime import datetime
    cleaner = SafeCleanup()
    cleaner.run()