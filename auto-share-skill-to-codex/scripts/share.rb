# frozen_string_literal: true
require 'yaml'
require 'pathname'
require 'optparse'
require 'fileutils'
require 'digest'

root = Pathname(Dir.home)
project = false
write = false
parser = OptionParser.new do |o|
  o.banner = 'ruby share.rb [--project ROOT] [--apply] NAME'
  o.on('--project ROOT') { |r| root = Pathname(r).realpath; project = true }
  o.on('--apply') { write = true }
end
parser.parse!
name = ARGV.first
abort parser.to_s unless ARGV.size == 1 && name.match?(/\A[A-Za-z0-9][A-Za-z0-9_-]*\z/)
# Global skills managed by this checkout use its installer for all three entries.
repo = Pathname(__FILE__).realpath.parent.parent.parent
manifest = repo.join('skills.txt')
if !project && manifest.file? && manifest.readlines(chomp: true).include?(name)
  installer = repo.join('scripts', 'install.py')
  abort '缺少仓库安装器' unless installer.file?
  args = ['-B', installer.to_s, '--only', name]
  args << '--check' unless write
  exec('python3', *args)
end
source = root.join('.claude', 'skills', name)
file = source.join('SKILL.md')
abort "主文件不存在或不可读 #{file}" unless file.file? && file.readable?
text = file.read(encoding: 'UTF-8')
header = text[/\A---\r?\n(.*?)^---[ \t]*\r?$/m, 1]
abort '缺少 YAML 头' unless header
begin
  meta = YAML.safe_load(header)
rescue Psych::Exception => e
  abort "无法解析 YAML (#{e.class})"
end
unless meta.is_a?(Hash) && meta['name'] == name && meta['description'].is_a?(String) && !meta['description'].strip.empty?
  abort 'name 必须与目录名相同，description 必须是非空字符串'
end
puts "主版本 #{source.realpath}"
extra = meta.keys - %w[name description metadata license allowed-tools]
puts "兼容性提示：检查附加元数据 #{extra.join(', ')}" unless extra.empty?
puts '兼容性提示：保留历史名称，新增技能建议使用小写短横线命名' unless name.match?(/\A[a-z0-9]+(-[a-z0-9]+)*\z/)
body = text.lines
lines = body.each_index.select { |i| body[i].match?(/AskUserQuestion|NotebookEdit|CLAUDE_PLUGIN_ROOT|\b(?:Bash|Read|Grep|Glob|WebFetch)\b|claude -p|model:\s*(?:sonnet|opus|haiku)/) }
puts "检查平台工具或模型依赖，行号 #{lines.map { |i| i+1 }.join(', ')}" unless lines.empty?
target, legacy = %w[.agents .codex].map { |base| root.join(base, 'skills', name) }
conflict = false
[target, legacy].each do |path|
  if path.symlink? && !path.exist?
    warn "断链 #{path}"
  elsif path.exist? && File.identical?(path, source)
    puts "已共享 #{path}"
    next
  elsif path.exist?
    other = path.join('SKILL.md')
    note = if other.file? && other.readable?
             Digest::SHA256.file(file) == Digest::SHA256.file(other) ? '入口内容相同' : '入口内容不同'
           else
             '缺少可读入口'
           end
    warn "同名冲突 #{path} (#{note})"
  else
    puts "未配置 #{path}" if path == target
    next
  end
  conflict = true
end
abort '未写入，请先核对冲突' if conflict
exit unless write && !target.exist?
[target.parent.parent, target.parent].each do |dir|
  abort "目标父目录为软链，请人工核对 #{dir}" if dir.symlink?
end
FileUtils.mkdir_p(target.parent)
link = project ? source.relative_path_from(target.parent) : source
target.make_symlink(link)
abort '创建后核验失败' unless File.identical?(target.join('SKILL.md'), file)
puts "已创建 #{target} -> #{link}"
