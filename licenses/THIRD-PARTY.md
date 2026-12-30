# 第三方组件

签装器 siboot-runner-aarch64 由下列源码编译，构建方法见 fork/build.sh。

- siboot 0.18.0（https://github.com/FrizzleM/siboot ，提交 4ae7ef8，minis/Cargo.toml 声明 MIT，Copyright (c) 2026 FrizzleM），本插件的修改见 fork/runner.patch。SideInstaller 子模块不参与编译。
- idevice 0.1.68（crates.io，MIT），以下为其许可：

    Copyright 2026 Jackson Coxson
    
    Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the “Software”), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
    
    The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
    
    THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

- isideload（https://github.com/nab138/isideload ，1.0.2，crates.io，MIT），以下为其许可：

    MIT License
    
    Copyright (c) 2026 nab138
    
    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:
    
    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.
    
    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.

- apple-codesign-quick 0.2.0 和 macho-ac 0.2.0（crates.io，MPL-2.0），未作修改，许可全文见 MPL-2.0.txt。源码：https://crates.io/crates/apple-codesign-quick/0.2.0 、https://crates.io/crates/macho-ac/0.2.0 。
- image/ 是 Apple 签名的开发者磁盘映像（Xcode_iOS_DDI_Personalized），版权归 Apple，未作修改，不在本插件的许可范围内。取自 https://github.com/doronz88/DeveloperDiskImage ，提交 e2aaeac。
- fork/login.rs、fork/error_text.rs、fork/runner.rs 为本插件自写代码（MIT）。
